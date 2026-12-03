from pathlib import Path
from typing import Callable, Optional

PROTECTED_PROCESSES = {
    "system", "smss.exe", "csrss.exe", "wininit.exe", "services.exe",
    "lsass.exe", "svchost.exe", "winlogon.exe", "explorer.exe", "dwm.exe"
}

BLOCKED_PATHS = [
    Path("C:/Windows"),
    Path("C:/Program Files"),
    Path("C:/Program Files (x86)"),
    Path("C:/ProgramData"),
]


class PermissionManager:
    def __init__(self, confirm_callback: Optional[Callable[[str], bool]] = None):
        # confirm_callback recebe a descrição da ação e bloqueia até o usuário aprovar na Ilha
        self._confirm_callback = confirm_callback

    def set_confirm_callback(self, callback: Callable[[str], bool]) -> None:
        self._confirm_callback = callback

    def is_path_safe(self, target: Path) -> bool:
        resolved = target.resolve()
        for blocked in BLOCKED_PATHS:
            if resolved == blocked or blocked in resolved.parents:
                return False
        return True

    def is_process_protected(self, process_name: str) -> bool:
        return process_name.lower().strip() in PROTECTED_PROCESSES

    def request_confirmation(self, action_description: str) -> bool:
        if self._confirm_callback is None:
            return False
        return self._confirm_callback(action_description)


permissions = PermissionManager()