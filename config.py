import os

from dotenv import load_dotenv

# Load environment variables from a .env file in the working directory.
load_dotenv()


def _as_bool(name: str, default: bool = False) -> bool:
    return os.environ.get(name, str(default)).lower() in ("1", "true", "yes", "on")


class Config:
    HOST = os.environ.get("HOST", "0.0.0.0")
    PORT = int(os.environ.get("PORT", "5000"))
    DEBUG = _as_bool("DEBUG")
    SECRET_KEY = os.environ.get("SECRET_KEY", "insecure-dev-key-change-me")
    DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///fieldbook.db")
    SESSION_COOKIE_SECURE = _as_bool("SESSION_COOKIE_SECURE")


config = Config()
