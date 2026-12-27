import os
from pathlib import Path

from dotenv import load_dotenv


class Settings:
    dotenv_path = Path(__file__).with_name(".env")
    load_dotenv(dotenv_path=dotenv_path)

    # Database configurations
    DB_NAME = os.getenv("DB_NAME", "jotchua_bot")
    DB_USER = os.getenv("DB_USER", "")
    DB_PASS = os.getenv("DB_PASS", "")
    DB_SERVER = os.getenv("DB_SERVER", "")
    DB_AUTH_SOURCE = os.getenv("DB_AUTH_SOURCE", "admin")

    # Bot configurations
    DEBUG = os.getenv("DEBUG", "true").strip().lower() in {"true", "1", "yes", "on"}
    BOT_TOKEN = os.getenv("BOT_TOKEN_DEV") if DEBUG else os.getenv("BOT_TOKEN")
    IMAGE_FALLBACK_URL = os.getenv("IMAGE_FALLBACK_URL", "https://placehold.co/400")


def get_settings():
    return Settings()
