import json
from pathlib import Path
from PySide6.QtCore import QObject, Signal, Slot
from config.settings import get_settings, update_env_values


class JarvisBridge(QObject):
    # Sinais Python -> JavaScript
    stateChanged = Signal(str, str)          # (estado: IDLE|LISTENING|THINKING|SPEAKING, texto)
    spectrumUpdated = Signal(str)            # JSON list[float] com 20 bandas (0.0 a 1.0)
    confirmationRequested = Signal(str)      # Descrição da ação crítica
    themeUpdated = Signal(str, str)          # (bg_color, accent_color)

    def __init__(self, on_user_text=None, on_mic_toggle=None, on_settings_saved=None):
        super().__init__()
        self._on_user_text = on_user_text
        self._on_mic_toggle = on_mic_toggle
        self._on_settings_saved = on_settings_saved
        self._confirm_callback = None

    def set_confirmation_resolver(self, resolver):
        self._confirm_callback = resolver

    @Slot(str)
    def sendCommand(self, text: str):
        if self._on_user_text and text.strip():
            self._on_user_text(text.strip())

    @Slot()
    def toggleMic(self):
        if self._on_mic_toggle:
            self._on_mic_toggle()

    @Slot(bool)
    def resolveConfirmation(self, approved: bool):
        if self._confirm_callback:
            self._confirm_callback(approved)

    @Slot(result=str)
    def getSettings(self) -> str:
        cfg = get_settings()
        return json.dumps({
            "gemini_api_key": cfg.gemini_api_key,
            "wake_word": cfg.wake_word,
            "theme_bg": cfg.theme_bg,
            "theme_accent": cfg.theme_accent,
            "obsidian_vault_path": cfg.obsidian_vault_path,
        })

    @Slot(str)
    def saveSettings(self, payload_json: str):
        data = json.loads(payload_json)
        updates = {
            "GEMINI_API_KEY": data.get("gemini_api_key", ""),
            "WAKE_WORD": data.get("wake_word", "felipe"),
            "THEME_BG": data.get("theme_bg", "#0D0D0D"),
            "THEME_ACCENT": data.get("theme_accent", "#E50914"),
            "OBSIDIAN_VAULT_PATH": data.get("obsidian_vault_path", ""),
        }
        update_env_values(updates)
        self.themeUpdated.emit(updates["THEME_BG"], updates["THEME_ACCENT"])
        if self._on_settings_saved:
            self._on_settings_saved()

    @Slot(result=str)
    def getPlugins(self) -> str:
        plugins_dir = Path("ui/plugins")
        loaded = []
        if not plugins_dir.exists():
            return "[]"

        for folder in plugins_dir.iterdir():
            manifest_path = folder / "manifest.json"
            if folder.is_dir() and manifest_path.exists():
                manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
                html_file = folder / manifest.get("entry_html", "widget.html")
                js_file = folder / manifest.get("entry_js", "widget.js")
                loaded.append({
                    "id": manifest.get("id", folder.name),
                    "name": manifest.get("name", folder.name),
                    "html": html_file.read_text(encoding="utf-8") if html_file.exists() else "",
                    "js": js_file.read_text(encoding="utf-8") if js_file.exists() else "",
                })
        return json.dumps(loaded)

    @Slot(result=str)
    def getSystemSnapshot(self) -> str:
        from tools.system_tools import get_system_stats
        return json.dumps(get_system_stats())