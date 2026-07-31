import json
import os
import sys
from pathlib import Path
from uuid import UUID

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI, File, HTTPException, Path as ApiPath, Query, UploadFile, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse

from backend.agents.coordinator import coordinator
from backend.config import (
    CORS_ALLOW_ORIGINS,
    MAX_DOCKER_LOG_TAIL,
    MAX_UPLOAD_BYTES,
    UPLOAD_CHUNK_BYTES,
)
from backend.models.schemas import CommandExecute, LogInput
from backend.services.history_service import history_service

CONTAINER_NAME_PATTERN = r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,127}$"
ALLOWED_UPLOAD_SUFFIXES = {".log", ".txt", ".json", ".csv"}
CONTROLLED_RUNNER_DETAIL = "写操作已禁用；请通过受控 Runner 完成审批、审计和执行。"

app = FastAPI(title="AIOps-Agent", description="只读智能运维诊断服务", version="1.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=list(CORS_ALLOW_ORIGINS),
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


@app.get("/")
async def root():
    return {"status": "ok", "service": "AIOps-Agent", "version": "1.1.0", "mode": "read-only"}


def _validate_websocket_origin(websocket: WebSocket) -> bool:
    origin = websocket.headers.get("origin")
    return origin is None or origin in CORS_ALLOW_ORIGINS


@app.websocket("/ws/analyze")
async def websocket_analyze(websocket: WebSocket):
    if not _validate_websocket_origin(websocket):
        await websocket.close(code=1008)
        return
    await websocket.accept()
    try:
        raw_request = await websocket.receive_text()
        request = json.loads(raw_request)
        input_data = LogInput(content=request.get("content", ""), source=request.get("source", "manual"))
        async for event in coordinator.analyze_stream(input_data.content):
            await websocket.send_text(json.dumps(event, ensure_ascii=False))
            if event.get("type") == "analysis_complete":
                _save_history(event.get("data", {}), input_data.content)
        await websocket.close()
    except WebSocketDisconnect:
        pass
    except Exception:
        await websocket.send_text(json.dumps({"type": "error", "message": "请求无效或超出限制"}, ensure_ascii=False))
        await websocket.close(code=1008)


def _save_history(analysis_data: dict, log_content: str) -> None:
    session_id = analysis_data.get("session_id", "")
    if not session_id:
        return
    history_service.save(session_id, {
        "session_id": session_id,
        "log_content": log_content,
        "errors": analysis_data.get("errors", []),
        "root_causes": analysis_data.get("root_causes", []),
        "solutions": analysis_data.get("solutions", []),
    })


def _sse_event(event: dict) -> str:
    return f"data: {json.dumps(event, ensure_ascii=False)}\n\n"


async def _analyze_stream_sse(log_content: str):
    async for event in coordinator.analyze_stream(log_content):
        yield _sse_event(event)
        if event.get("type") == "analysis_complete":
            _save_history(event.get("data", {}), log_content)


@app.post("/api/analyze")
async def analyze_log(input_data: LogInput):
    return StreamingResponse(
        _analyze_stream_sse(input_data.content),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "Connection": "keep-alive", "X-Accel-Buffering": "no"},
    )


async def _read_upload_limited(file: UploadFile) -> str:
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in ALLOWED_UPLOAD_SUFFIXES:
        raise HTTPException(status_code=415, detail="仅支持 .log、.txt、.json、.csv 日志文件")

    content = bytearray()
    try:
        while chunk := await file.read(UPLOAD_CHUNK_BYTES):
            if len(content) + len(chunk) > MAX_UPLOAD_BYTES:
                raise HTTPException(status_code=413, detail="上传日志超过 512 KiB 限制")
            content.extend(chunk)
    finally:
        await file.close()
    if not content:
        raise HTTPException(status_code=422, detail="上传日志不能为空")
    return content.decode("utf-8", errors="replace")


@app.post("/api/analyze/upload")
async def analyze_upload(file: UploadFile = File(...)):
    log_content = await _read_upload_limited(file)
    # Reuse the same character bound for decoded multi-byte input.
    LogInput(content=log_content, source="upload")
    return StreamingResponse(
        _analyze_stream_sse(log_content),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "Connection": "keep-alive", "X-Accel-Buffering": "no"},
    )


@app.post("/api/execute")
async def execute_command(_: CommandExecute):
    raise HTTPException(status_code=403, detail=CONTROLLED_RUNNER_DETAIL)


@app.get("/api/monitor")
async def get_monitor():
    return JSONResponse(content=coordinator.get_monitor_data())


@app.get("/api/docker/containers")
async def get_docker_containers():
    return JSONResponse(content={"containers": coordinator.get_docker_containers()})


@app.get("/api/docker/logs/{container_name}")
async def get_container_logs(
    container_name: str = ApiPath(..., pattern=CONTAINER_NAME_PATTERN),
    tail: int = Query(default=100, ge=1, le=MAX_DOCKER_LOG_TAIL),
):
    return JSONResponse(content={"container": container_name, "logs": coordinator.get_docker_logs(container_name, tail)})


@app.post("/api/docker/restart/{container_name}")
async def restart_container(container_name: str = ApiPath(..., pattern=CONTAINER_NAME_PATTERN)):
    raise HTTPException(status_code=403, detail=CONTROLLED_RUNNER_DETAIL)


@app.get("/api/history")
async def get_history():
    return JSONResponse(content={"records": history_service.list_all()})


@app.get("/api/history/{session_id}")
async def get_history_detail(session_id: UUID):
    return JSONResponse(content=history_service.load(str(session_id)))


@app.delete("/api/history/{session_id}")
async def delete_history(session_id: UUID):
    raise HTTPException(status_code=403, detail=CONTROLLED_RUNNER_DETAIL)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8001, ws_max_size=MAX_UPLOAD_BYTES)
