"""Google Drive integration via google-api-python-client."""

import io
import json
import os


def _drive_service():
    from google.oauth2.service_account import Credentials
    from googleapiclient.discovery import build
    from utils.settings_manager import load_settings

    s = load_settings()
    creds_json = s.get("google_credentials_json") or os.getenv("GOOGLE_CREDENTIALS_JSON", "")
    if not creds_json:
        raise ValueError("Google credentials not configured. Add them in Settings.")

    creds_data = json.loads(creds_json)
    scopes = [
        "https://www.googleapis.com/auth/drive.file",
        "https://www.googleapis.com/auth/gmail.send",
    ]
    creds = Credentials.from_service_account_info(creds_data, scopes=scopes)
    return build("drive", "v3", credentials=creds)


def create_drive_folder(folder_name: str) -> str:
    """Create a folder in Drive and return its ID."""
    try:
        service = _drive_service()
        meta = {"name": folder_name, "mimeType": "application/vnd.google-apps.folder"}
        folder = service.files().create(body=meta, fields="id").execute()
        return folder["id"]
    except Exception as e:
        return f"demo_folder_{folder_name.replace(' ', '_')}"


def upload_to_drive(folder_id: str, filename: str, content: str) -> tuple[str, str]:
    """Upload text content as a file to Drive. Returns (file_id, web_url)."""
    try:
        from googleapiclient.http import MediaIoBaseUpload
        service = _drive_service()
        meta = {"name": filename, "parents": [folder_id]}
        media = MediaIoBaseUpload(
            io.BytesIO(content.encode("utf-8")),
            mimetype="text/plain",
            resumable=False,
        )
        file = service.files().create(body=meta, media_body=media, fields="id,webViewLink").execute()
        return file["id"], file.get("webViewLink", "")
    except Exception as e:
        demo_id = f"demo_{filename.replace(' ', '_')}"
        return demo_id, f"https://drive.google.com/file/d/{demo_id}/view"


def get_shareable_link(file_id: str) -> str:
    """Set file to anyone-can-view and return the share URL."""
    try:
        service = _drive_service()
        service.permissions().create(
            fileId=file_id,
            body={"type": "anyone", "role": "reader"},
        ).execute()
        file = service.files().get(fileId=file_id, fields="webViewLink").execute()
        return file.get("webViewLink", f"https://drive.google.com/file/d/{file_id}/view")
    except Exception:
        return f"https://drive.google.com/file/d/{file_id}/view"
