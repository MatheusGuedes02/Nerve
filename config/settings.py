import os
from pathlib import Path
from dotenv import load_dotenv, set_key
from pydantic import BaseModel

ENV_PATH = Path(".env")
load_dotenv(dotenv_path=ENV_PATH)


class AppSettings(BaseModel):
    gemini_api_key: str = os.getenv("GEMINI_API_KEY", "")
    gemini_model: str = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    wake_word: str = os.getenv("WAKE_WORD", "felipe")
    theme_bg: str = os.getenv("THEME_BG", "#0D0D0D")
    theme_accent: str = os.getenv("THEME_ACCENT", "#E50914")
    obsidian_vault_path: str = os.getenv("OBSIDIAN_VAULT_PATH", "")
    spotipy_client_id: str = os.getenv("SPOTIPY_CLIENT_ID", "")
    spotipy_client_secret: str = os.getenv("SPOTIPY_CLIENT_SECRET", "")
    spotipy_redirect_uri: str = os.getenv("SPOTIPY_REDIRECT_URI", "http://127.0.0.1:8888/callback")
    google_calendar_credentials: str = os.getenv("GOOGLE_CALENDAR_CREDENTIALS", "config/credentials.json")


def get_settings() -> AppSettings:
    load_dotenv(dotenv_path=ENV_PATH, override=True)
    return AppSettings(
        gemini_api_key=os.getenv("GEMINI_API_KEY", ""),
        gemini_model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
        wake_word=os.getenv("WAKE_WORD", "felipe"),
        theme_bg=os.getenv("THEME_BG", "#0D0D0D"),
        theme_accent=os.getenv("THEME_ACCENT", "#E50914"),
        obsidian_vault_path=os.getenv("OBSIDIAN_VAULT_PATH", ""),
        spotipy_client_id=os.getenv("SPOTIPY_CLIENT_ID", ""),
        spotipy_client_secret=os.getenv("SPOTIPY_CLIENT_SECRET", ""),
        spotipy_redirect_uri=os.getenv("SPOTIPY_REDIRECT_URI", "http://127.0.0.1:8888/callback"),
        google_calendar_credentials=os.getenv("GOOGLE_CALENDAR_CREDENTIALS", "config/credentials.json"),
    )


def update_env_values(updates: dict[str, str]) -> None:
    if not ENV_PATH.exists():
        ENV_PATH.touch()
    for key, value in updates.items():
        set_key(str(ENV_PATH), key, value)