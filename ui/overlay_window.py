import ctypes
from pathlib import Path
from PySide6.QtCore import Qt, QUrl
from PySide6.QtWidgets import QApplication, QMainWindow
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWebChannel import QWebChannel

GWL_EXSTYLE = -20
WS_EX_NOACTIVATE = 0x08000000
WS_EX_TOOLWINDOW = 0x00000080
WS_EX_TOPMOST = 0x00000008


class DynamicIslandWindow(QMainWindow):
    def __init__(self, bridge):
        super().__init__()
        self.bridge = bridge

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
            | Qt.WindowType.WindowDoesNotAcceptFocus
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)

        # Área ampla o suficiente para acomodar a ilha expandida e o modal de configurações
        self.win_width = 560
        self.win_height = 420
        screen = QApplication.primaryScreen().geometry()
        x = (screen.width() - self.win_width) // 2
        self.setGeometry(x, 8, self.win_width, self.win_height)

        self.web_view = QWebEngineView(self)
        self.web_view.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.web_view.page().setBackgroundColor(Qt.GlobalColor.transparent)

        self.channel = QWebChannel(self.web_view.page())
        self.channel.registerObject("jarvisBridge", self.bridge)
        self.web_view.page().setWebChannel(self.channel)

        html_path = Path("ui/web/index.html").resolve()
        self.web_view.load(QUrl.fromLocalFile(str(html_path)))
        self.setCentralWidget(self.web_view)

    def showEvent(self, event):
        super().showEvent(event)
        self._apply_win32_no_activate()

    def _apply_win32_no_activate(self):
        hwnd = int(self.winId())
        user32 = ctypes.windll.user32
        ex_style = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
        user32.SetWindowLongW(
            hwnd, GWL_EXSTYLE, ex_style | WS_EX_NOACTIVATE | WS_EX_TOOLWINDOW | WS_EX_TOPMOST
        )