import json
from typing import Tuple

from backend.services.shell_service import shell_service


class ExecutionAgent:
    """Read-only local diagnostics. Mutations belong in an audited Runner."""

    def execute(self, command: str, target: str = "shell") -> Tuple[str, str, int, bool]:
        return "", "命令执行已禁用；请通过受控 Runner 审批执行。", 403, False

    def get_docker_containers(self) -> list:
        stdout, stderr, _, success = shell_service.docker_readonly(
            ["ps", "--format", "{{json .}}"]
        )
        if not success:
            return []
        containers = []
        for line in stdout.splitlines():
            try:
                containers.append(json.loads(line))
            except json.JSONDecodeError:
                continue
        return containers

    def get_docker_logs(self, container_name: str, tail: int = 100) -> str:
        stdout, stderr, _, success = shell_service.docker_readonly(
            ["logs", "--tail", str(tail), container_name]
        )
        return stdout if success else stderr

    def restart_docker_container(self, container_name: str) -> Tuple[str, str, int, bool]:
        return "", "容器重启已禁用；请通过受控 Runner 审批执行。", 403, False


execution_agent = ExecutionAgent()
