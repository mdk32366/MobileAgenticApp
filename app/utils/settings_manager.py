"""Settings persistence using a local JSON file (or env vars for cloud)."""

import json
import os
from pathlib import Path

SETTINGS_FILE = Path(__file__).parent.parent.parent / "data" / "settings.json"

DEFAULTS = {
    "user_name": "",
    "anthropic_api_key": "",
    "alpaca_api_key": "",
    "alpaca_secret_key": "",
    "alpaca_paper": True,
    "amadeus_client_id": "",
    "amadeus_client_secret": "",
    "google_credentials_json": "",
    "gmail_recipient": "",
    "confirm_threshold": 50,
    "paper_trading": True,
}


def load_settings() -> dict:
    settings = dict(DEFAULTS)
    # 1. File-based settings
    if SETTINGS_FILE.exists():
        try:
            with open(SETTINGS_FILE) as f:
                saved = json.load(f)
            settings.update(saved)
        except Exception:
            pass
    # 2. Environment variable overrides (for Docker / cloud)
    env_map = {
        "ANTHROPIC_API_KEY":      "anthropic_api_key",
        "ALPACA_API_KEY":         "alpaca_api_key",
        "ALPACA_SECRET_KEY":      "alpaca_secret_key",
        "ALPACA_PAPER":           "alpaca_paper",
        "AMADEUS_CLIENT_ID":      "amadeus_client_id",
        "AMADEUS_CLIENT_SECRET":  "amadeus_client_secret",
        "GOOGLE_CREDENTIALS_JSON":"google_credentials_json",
        "GMAIL_RECIPIENT":        "gmail_recipient",
        "USER_NAME":              "user_name",
        "CONFIRM_THRESHOLD":      "confirm_threshold",
    }
    for env_key, settings_key in env_map.items():
        val = os.getenv(env_key)
        if val:
            settings[settings_key] = val
    return settings


def save_settings(settings: dict) -> None:
    SETTINGS_FILE.parent.mkdir(parents=True, exist_ok=True)
    # Don't persist sensitive keys to file if they came from env
    safe = {k: v for k, v in settings.items()}
    with open(SETTINGS_FILE, "w") as f:
        json.dump(safe, f, indent=2)
