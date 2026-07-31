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

# Per-request bounds avoid unbounded memory use in the API process.
MAX_LOG_INPUT_CHARS = 512 * 1024
MAX_UPLOAD_BYTES = 512 * 1024
UPLOAD_CHUNK_BYTES = 64 * 1024
MAX_DOCKER_LOG_TAIL = 500
MAX_HISTORY_RECORDS = 100
DOCKER_TIMEOUT_SECONDS = 10

# Never default to a wildcard origin. Set exact comma-separated production origins.
CORS_ALLOW_ORIGINS = tuple(
    origin.strip()
    for origin in os.getenv(
        "CORS_ALLOW_ORIGINS", "http://localhost:3000,http://localhost:5173"
    ).split(",")
    if origin.strip()
)
