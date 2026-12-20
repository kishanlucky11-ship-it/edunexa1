"""Application configuration for EduNexa EMS Flask backend."""

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent


class Config:
    SECRET_KEY = os.environ.get("FLASK_SECRET_KEY", "edunexa-dev-secret-change-in-prod")
    DATABASE_PATH = Path(os.environ.get("EDUNEXA_DB_PATH", str(BASE_DIR / "app" / "db" / "edunexa.db")))
    OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "llama3.2")
    HOST = os.environ.get("FLASK_HOST", "127.0.0.1")
    PORT = int(os.environ.get("FLASK_PORT", "5000"))
    DEBUG = os.environ.get("FLASK_DEBUG", "1") == "1"
