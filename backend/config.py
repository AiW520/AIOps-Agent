import os
from dotenv import load_dotenv

env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env")
if os.path.exists(env_path):
    load_dotenv(env_path)

DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "your-deepseek-api-key-here")
DEEPSEEK_BASE_URL = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
DEEPSEEK_MODEL = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")

MAX_RETRIES = 3
REQUEST_TIMEOUT = 60

HISTORY_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "history")

ALLOWED_COMMANDS = [
    "systemctl", "docker", "kubectl",
    "ps", "top", "free", "df", "du",
    "netstat", "ss", "curl", "wget",
    "grep", "awk", "sed", "cat", "tail", "head",
    "ls", "find", "chmod", "chown",
    "ping", "traceroute", "nslookup",
    "kill", "killall", "pkill",
]

FORBIDDEN_PATTERNS = [
    "rm -rf /",
    "mkfs",
    "dd if=",
    ":(){ :|:& };:",
    "> /dev/sda",
]
