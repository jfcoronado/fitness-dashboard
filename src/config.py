from __future__ import annotations

import os
from pathlib import Path

try:
    from dotenv import load_dotenv
except ModuleNotFoundError:
    load_dotenv = None


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DB_DIR = BASE_DIR / "db"
SCHEMA_PATH = DB_DIR / "schema.sql"

if load_dotenv:
    load_dotenv(BASE_DIR / ".env")
else:
    env_path = BASE_DIR / ".env"
    if env_path.exists():
        for line in env_path.read_text().splitlines():
            if not line or line.strip().startswith("#") or "=" not in line:
                continue
            name, value = line.split("=", 1)
            os.environ.setdefault(name.strip(), value.strip().strip("'\""))


def env(name: str, default: str | None = None) -> str | None:
    return os.getenv(name, default)


def database_path() -> Path:
    database_url = env("DATABASE_URL", "sqlite:///db/fitness.db") or "sqlite:///db/fitness.db"
    if database_url.startswith("sqlite:///"):
        raw_path = database_url.replace("sqlite:///", "", 1)
        path = Path(raw_path)
        return path if path.is_absolute() else BASE_DIR / path
    return DB_DIR / "fitness.db"


TARGET_WEIGHT_LB = float(env("TARGET_WEIGHT_LB", "176") or 176)
STARTING_WEIGHT_LB = float(env("STARTING_WEIGHT_LB", "190") or 190)
HEIGHT_CM = float(env("HEIGHT_CM", "179") or 179)
