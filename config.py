import os
from dotenv import load_dotenv

load_dotenv()

def _get_required_env(key: str) -> str:
    value = os.getenv(key)
    if not value:
        raise ValueError(f"Falta la variable de entorno obligatoria: {key}")
    return value

TELEGRAM_TOKEN = _get_required_env("TELEGRAM_TOKEN")
AUTHORIZED_USER_ID = int(_get_required_env("AUTHORIZED_USER_ID"))
DEEPSEEK_API_KEY = _get_required_env("DEEPSEEK_API_KEY")

GMAIL_USER = _get_required_env("GMAIL_USER")
GMAIL_APP_PASSWORD = _get_required_env("GMAIL_APP_PASSWORD")
GMAIL_FOLDER = os.getenv("GMAIL_FOLDER", '"[Gmail]/Importantes"')

CHECK_INTERVAL_SECONDS = int(os.getenv("CHECK_INTERVAL_SECONDS", "300"))
