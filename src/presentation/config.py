import os

from dotenv import load_dotenv

load_dotenv()


class Config:
    """Central configuration loaded from environment variables.

    All values are read at import time. Missing required variables raise
    immediately so the app fails fast at startup rather than at runtime.
    """

    GEMINI_API_KEY: str = os.environ["GEMINI_API_KEY"]
    GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
    SCHEDULER_INTERVAL_MINUTES: int = int(
        os.getenv("SCHEDULER_INTERVAL_MINUTES", "30")
    )
    SECRET_KEY: str = os.getenv("SECRET_KEY", "dev-local-secret-key")
    FLASK_DEBUG: bool = os.getenv("FLASK_DEBUG", "true").lower() == "true"
