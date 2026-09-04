import os
import sys
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv

# Repo root (ripple/) — shared models live here
REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

load_dotenv(REPO_ROOT / ".env")
load_dotenv(Path(__file__).resolve().parents[2] / ".env")


@lru_cache
def get_settings() -> dict:
    cache_path = Path(os.getenv("CACHE_STORAGE_PATH", "./cache_storage"))
    if not cache_path.is_absolute():
        cache_path = Path(__file__).resolve().parents[2] / cache_path

    return {
        "database_url": os.getenv(
            "DATABASE_URL", "postgresql://ripple:password@localhost:5432/ripple_db"
        ),
        "cache_storage_path": cache_path,
        "cache_max_bytes": int(os.getenv("CACHE_MAX_BYTES", str(10 * 1024**3))),
        "file_ttl_days": int(os.getenv("FILE_TTL_DAYS", "30")),
        "popularity_pin_threshold": int(os.getenv("POPULARITY_PIN_THRESHOLD", "50")),
        "admin_secret_key": os.getenv("ADMIN_SECRET_KEY", "change_me"),
        "intelligence_url": os.getenv("INTELLIGENCE_URL", "http://localhost:8001"),
        "gemini_api_key": os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY", ""),
        "gemini_model": os.getenv("GEMINI_MODEL", "gemini-1.5-flash"),
    }
