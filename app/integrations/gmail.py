"""Gmail integration — send delivery emails via Google API."""

import base64
import json
import os
from email.mime.text import MIMEText


def _gmail_service():
    from google.oauth2.service_account import Credentials
    from googleapiclient.discovery import build
    from utils.settings_manager import load_settings

    s = load_settings()
    creds_json = s.get("google_credentials_json") or os.getenv("GOOGLE_CREDENTIALS_JSON", "")
    if not creds_json:
        raise ValueError("Google credentials not configured.")

    creds_data = json.loads(creds_json)
    scopes = ["https://www.googleapis.com/auth/gmail.send"]
    creds = Credentials.from_service_account_info(creds_data, scopes=scopes)
    return build("gmail", "v1", credentials=creds)


def send_delivery_email(subject: str, body: str) -> bool:
    """Send an email to the configured recipient. Returns True on success."""
    try:
        from utils.settings_manager import load_settings
        s = load_settings()
        recipient = s.get("gmail_recipient") or os.getenv("GMAIL_RECIPIENT", "")
        if not recipient:
            raise ValueError("Gmail recipient not configured in Settings.")

        service = _gmail_service()
        msg = MIMEText(body, "plain")
        msg["to"]      = recipient
        msg["subject"] = subject

        encoded = base64.urlsafe_b64encode(msg.as_bytes()).decode()
        service.users().messages().send(
            userId="me", body={"raw": encoded}
        ).execute()
        return True

    except Exception as e:
        # Log but don't crash — the Drive upload still succeeded
        print(f"Gmail send failed: {e}")
        return False
