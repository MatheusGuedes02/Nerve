import asyncio
import spotipy
from spotipy.oauth2 import SpotifyOAuth
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
from winrt.windows.media.control import GlobalSystemMediaTransportControlsSessionManager as MediaManager
from config.settings import get_settings


def control_windows_media(action: str) -> str:
    """Controla a mídia global do Windows: 'play_pause', 'next', 'previous'."""
    async def _run():
        manager = await MediaManager.request_async()
        session = manager.get_current_session()
        if not session:
            return "Nenhuma mídia ativa encontrada no Windows."
        if action == "play_pause":
            await session.try_toggle_play_pause_async()
        elif action == "next":
            await session.try_skip_next_async()
        elif action == "previous":
            await session.try_skip_previous_async()
        else:
            return f"Ação desconhecida: {action}"
        return f"Comando de mídia '{action}' executado."

    return asyncio.run(_run())


def set_system_volume(level_percent: int) -> str:
    """Define o volume mestre do Windows entre 0 e 100."""
    level = max(0, min(100, level_percent)) / 100.0
    devices = AudioUtilities.GetSpeakers()
    interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
    volume = cast(interface, POINTER(IAudioEndpointVolume))
    volume.SetMasterVolumeLevelScalar(level, None)
    return f"Volume ajustado para {level_percent}%."


def play_spotify_query(query: str, search_type: str = "track") -> str:
    """Busca e reproduz uma música, artista ou playlist no Spotify ativo (search_type: 'track', 'playlist', 'album')."""
    cfg = get_settings()
    if not cfg.spotipy_client_id or not cfg.spotipy_client_secret:
        return "Credenciais do Spotify não configuradas no .env."

    sp = spotipy.Spotify(auth_manager=SpotifyOAuth(
        client_id=cfg.spotipy_client_id,
        client_secret=cfg.spotipy_client_secret,
        redirect_uri=cfg.spotipy_redirect_uri,
        scope="user-modify-playback-state user-read-playback-state",
    ))

    results = sp.search(q=query, type=search_type, limit=1)
    items = results.get(f"{search_type}s", {}).get("items", [])
    if not items:
        return f"Nada encontrado no Spotify para '{query}'."

    uri = items[0]["uri"]
    name = items[0]["name"]
    if search_type == "track":
        sp.start_playback(uris=[uri])
    else:
        sp.start_playback(context_uri=uri)
    return f"Tocando no Spotify: {name}"