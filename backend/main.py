import json
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse

from backend.agents.coordinator import coordinator
from backend.models.schemas import LogInput, CommandExecute
from backend.services.history_service import history_service

app = FastAPI(
    title="AIOps-Agent",
    description="智能运维多Agent系统",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    return {"status": "ok", "service": "AIOps-Agent", "version": "1.0.0"}


@app.websocket("/ws/analyze")
async def websocket_analyze(websocket: WebSocket):
    await websocket.accept()
    try:
        data = await websocket.receive_text()
        request = json.loads(data)
        log_content = request.get("content", "")

        async for event in coordinator.analyze_stream(log_content):
            await websocket.send_text(json.dumps(event, ensure_ascii=False))

            if event.get("type") == "analysis_complete":
                analysis_data = event.get("data", {})
                history_service.save(
                    analysis_data.get("session_id", ""),
                    {
                        "session_id": analysis_data.get("session_id", ""),
                        "log_content": log_content,
                        "errors": analysis_data.get("errors", []),
                        "root_causes": analysis_data.get("root_causes", []),
                        "solutions": analysis_data.get("solutions", []),
                    },
                )

        await websocket.close()
    except WebSocketDisconnect:
        pass
    except Exception as e:
        await websocket.send_text(json.dumps({"type": "error", "message": str(e)}, ensure_ascii=False))
        await websocket.close()


def _sse_event(event: dict) -> str:
    return f"data: {json.dumps(event, ensure_ascii=False)}\n\n"


async def _analyze_stream_sse(log_content: str):
    async for event in coordinator.analyze_stream(log_content):
        yield _sse_event(event)
        if event.get("type") == "analysis_complete":
            analysis_data = event.get("data", {})
            history_service.save(
                analysis_data.get("session_id", ""),
                {
                    "session_id": analysis_data.get("session_id", ""),
                    "log_content": log_content,
                    "errors": analysis_data.get("errors", []),
                    "root_causes": analysis_data.get("root_causes", []),
                    "solutions": analysis_data.get("solutions", []),
                },
            )


@app.post("/api/analyze")
async def analyze_log(input_data: LogInput):
    return StreamingResponse(
        _analyze_stream_sse(input_data.content),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@app.post("/api/analyze/upload")
async def analyze_upload(file: UploadFile = File(...)):
    content = await file.read()
    log_content = content.decode("utf-8", errors="ignore")
    return StreamingResponse(
        _analyze_stream_sse(log_content),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@app.post("/api/execute")
async def execute_command(cmd: CommandExecute):
    result = coordinator.execute_command(cmd.session_id, cmd.command, cmd.target)
    return JSONResponse(content=result)


@app.get("/api/monitor")
async def get_monitor():
    data = coordinator.get_monitor_data()
    return JSONResponse(content=data)


@app.get("/api/docker/containers")
async def get_docker_containers():
    containers = coordinator.get_docker_containers()
    return JSONResponse(content={"containers": containers})


@app.get("/api/docker/logs/{container_name}")
async def get_container_logs(container_name: str, tail: int = 100):
    logs = coordinator.get_docker_logs(container_name, tail)
    return JSONResponse(content={"container": container_name, "logs": logs})


@app.post("/api/docker/restart/{container_name}")
async def restart_container(container_name: str):
    result = coordinator.restart_docker_container(container_name)
    return JSONResponse(content=result)


@app.get("/api/history")
async def get_history():
    records = history_service.list_all()
    return JSONResponse(content={"records": records})


@app.get("/api/history/{session_id}")
async def get_history_detail(session_id: str):
    data = history_service.load(session_id)
    return JSONResponse(content=data)


@app.delete("/api/history/{session_id}")
async def delete_history(session_id: str):
    history_service.delete(session_id)
    return JSONResponse(content={"status": "ok"})


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
