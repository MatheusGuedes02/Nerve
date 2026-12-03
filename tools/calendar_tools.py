from datetime import datetime, timezone
from pathlib import Path
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from config.settings import get_settings

SCOPES = ["https://www.googleapis.com/auth/calendar"]
TOKEN_PATH = Path("config/token.json")


def _get_calendar_service():
    creds_path = Path(get_settings().google_calendar_credentials)
    creds = None
    if TOKEN_PATH.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_PATH), SCOPES)
    if not creds or not creds.valid:
        if not creds_path.exists():
            raise FileNotFoundError("Arquivo credentials.json do Google Calendar não encontrado.")
        flow = InstalledAppFlow.from_client_secrets_file(str(creds_path), SCOPES)
        creds = flow.run_local_server(port=0)
        TOKEN_PATH.write_text(creds.to_json(), encoding="utf-8")
    return build("calendar", "v3", credentials=creds)


def list_upcoming_events(max_results: int = 5) -> list[dict] | str:
    """Lista os próximos eventos agendados no Google Calendar do usuário."""
    try:
        service = _get_calendar_service()
        now = datetime.now(timezone.utc).isoformat()
        events_result = service.events().list(
            calendarId="primary", timeMin=now, maxResults=max_results,
            singleEvents=True, orderBy="startTime"
        ).execute()
        events = events_result.get("items", [])
        return [
            {"summary": e.get("summary", "Sem título"), "start": e["start"].get("dateTime", e["start"].get("date"))}
            for e in events
        ]
    except Exception as e:
        return f"Erro ao consultar agenda: {e}"


def create_calendar_event(summary: str, start_iso: str, end_iso: str, description: str = "") -> str:
    """Cria um evento no Google Calendar. Datas devem estar em formato ISO-8601 (ex: 2026-12-04T15:00:00-03:00)."""
    try:
        service = _get_calendar_service()
        event = {
            "summary": summary,
            "description": description,
            "start": {"dateTime": start_iso},
            "end": {"dateTime": end_iso},
        }
        created = service.events().insert(calendarId="primary", body=event).execute()
        return f"Evento criado: {created.get('summary')} ({created.get('htmlLink')})"
    except Exception as e:
        return f"Erro ao criar evento: {e}"