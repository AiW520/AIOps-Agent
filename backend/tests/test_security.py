import inspect
import uuid

from fastapi.testclient import TestClient

from backend.main import app
from backend.services.shell_service import ShellService


client = TestClient(app)


def test_command_execution_is_disabled():
    response = client.post(
        "/api/execute",
        json={"session_id": str(uuid.uuid4()), "command": "id", "target": "shell"},
    )
    assert response.status_code == 403
    assert "受控 Runner" in response.json()["detail"]


def test_container_restart_is_disabled():
    response = client.post("/api/docker/restart/example-service")
    assert response.status_code == 403
    assert "受控 Runner" in response.json()["detail"]


def test_history_deletion_is_disabled():
    response = client.delete(f"/api/history/{uuid.uuid4()}")
    assert response.status_code == 403


def test_docker_log_inputs_are_bounded_before_execution():
    assert client.get("/api/docker/logs/example-service?tail=501").status_code == 422
    assert client.get("/api/docker/logs/../../etc/passwd?tail=1").status_code in {404, 422}


def test_log_body_has_a_size_limit():
    response = client.post("/api/analyze", json={"content": "x" * (512 * 1024 + 1)})
    assert response.status_code == 422


def test_upload_has_extension_and_size_limits():
    invalid_type = client.post("/api/analyze/upload", files={"file": ("../secrets.exe", b"x")})
    assert invalid_type.status_code == 415

    too_large = client.post(
        "/api/analyze/upload",
        files={"file": ("service.log", b"x" * (512 * 1024 + 1))},
    )
    assert too_large.status_code == 413


def test_history_identifier_must_be_uuid():
    assert client.get("/api/history/not-a-uuid").status_code == 422


def test_readonly_process_runner_never_uses_a_shell():
    source = inspect.getsource(ShellService.run_readonly)
    assert "shell=True" not in source
    assert "shell=False" in source
