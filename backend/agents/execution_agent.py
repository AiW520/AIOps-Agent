from typing import Dict, Any, Tuple
from backend.services.shell_service import shell_service


class ExecutionAgent:
    def __init__(self):
        self.name = "执行Agent"
        self.role = "负责安全执行系统命令和Docker操作"

    async def think(self, context: Dict[str, Any]) -> str:
        return "命令执行Agent已就绪，等待执行指令。"

    async def think_stream(self, context: Dict[str, Any]):
        yield "命令执行Agent已就绪，等待执行指令。"

    def execute(self, command: str, target: str = "shell") -> Tuple[str, str, int, bool]:
        if target == "docker":
            return shell_service.execute_docker(command)
        else:
            return shell_service.execute(command)

    def get_docker_containers(self) -> list:
        stdout, stderr, code, success = shell_service.execute_docker("ps --format '{{json .}}'")
        if not success:
            return []
        containers = []
        for line in stdout.split("\n"):
            if line.strip():
                try:
                    import json
                    containers.append(json.loads(line))
                except Exception:
                    continue
        return containers

    def get_docker_logs(self, container_name: str, tail: int = 100) -> str:
        stdout, stderr, code, success = shell_service.execute_docker(
            f"logs --tail {tail} {container_name}"
        )
        return stdout if success else stderr

    def restart_docker_container(self, container_name: str) -> Tuple[str, str, int, bool]:
        return shell_service.execute_docker(f"restart {container_name}")


execution_agent = ExecutionAgent()
