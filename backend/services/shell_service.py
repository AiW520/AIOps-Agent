import subprocess
from typing import Sequence, Tuple

from backend.config import DOCKER_TIMEOUT_SECONDS


class ShellService:
    @staticmethod
    def run_readonly(argv: Sequence[str], timeout: int = DOCKER_TIMEOUT_SECONDS) -> Tuple[str, str, int, bool]:
        """Run a fixed, caller-constructed read-only command without a shell."""
        try:
            result = subprocess.run(
                list(argv),
                shell=False,
                capture_output=True,
                text=True,
                timeout=timeout,
                check=False,
            )
            stdout = result.stdout.strip()
            stderr = result.stderr.strip()
            return stdout, stderr, result.returncode, result.returncode == 0
        except subprocess.TimeoutExpired:
            return "", "只读查询超时", -1, False
        except Exception as exc:
            return "", str(exc), -1, False

    @staticmethod
    def docker_readonly(args: Sequence[str]) -> Tuple[str, str, int, bool]:
        """Docker arguments are fixed by the read-only execution agent."""
        return ShellService.run_readonly(["docker", *args])


shell_service = ShellService()
