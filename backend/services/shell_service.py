import subprocess
import shlex
from typing import Tuple
from backend.config import ALLOWED_COMMANDS, FORBIDDEN_PATTERNS


class ShellService:
    @staticmethod
    def is_command_safe(command: str) -> Tuple[bool, str]:
        cmd_lower = command.lower().strip()

        for pattern in FORBIDDEN_PATTERNS:
            if pattern.lower() in cmd_lower:
                return False, f"禁止执行危险命令: 匹配到禁止模式 '{pattern}'"

        tokens = shlex.split(command)
        if not tokens:
            return False, "空命令"

        main_cmd = tokens[0].split("/")[-1]

        if main_cmd not in ALLOWED_COMMANDS:
            return False, f"不允许的命令: {main_cmd}，仅允许: {', '.join(ALLOWED_COMMANDS)}"

        return True, ""

    @staticmethod
    def execute(command: str, timeout: int = 30) -> Tuple[str, str, int, bool]:
        is_safe, reason = ShellService.is_command_safe(command)
        if not is_safe:
            return "", reason, -1, False

        try:
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=timeout,
            )
            stdout = result.stdout.strip()
            stderr = result.stderr.strip()
            exit_code = result.returncode
            success = exit_code == 0
            return stdout, stderr, exit_code, success
        except subprocess.TimeoutExpired:
            return "", "命令执行超时", -1, False
        except Exception as e:
            return "", str(e), -1, False

    @staticmethod
    def execute_docker(command: str, timeout: int = 30) -> Tuple[str, str, int, bool]:
        full_command = f"docker {command}"
        is_safe, reason = ShellService.is_command_safe(full_command)
        if not is_safe:
            return "", reason, -1, False

        return ShellService.execute(full_command, timeout)


shell_service = ShellService()
