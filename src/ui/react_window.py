import sys
from pathlib import Path

from PySide6.QtCore import QUrl
from PySide6.QtWebChannel import QWebChannel
from PySide6.QtWebEngineCore import QWebEngineSettings
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWidgets import QMainWindow

from ..web_bridge import WebBridge


class ReactMainWindow(QMainWindow):
    """Desktop host for the bundled React frontend."""

    def __init__(self, db_manager, file_manager, parent=None):
        super().__init__(parent)
        self.setWindowTitle("NEW PREMIER CNC TRAINING CENTRE - Student Management System")
        self.resize(1340, 820)

        self.browser = QWebEngineView(self)
        self.browser.settings().setAttribute(QWebEngineSettings.LocalContentCanAccessFileUrls, True)
        self.browser.settings().setAttribute(QWebEngineSettings.LocalContentCanAccessRemoteUrls, False)
        self.setCentralWidget(self.browser)

        self.bridge = WebBridge(db_manager, file_manager, self)
        self.channel = QWebChannel(self.browser.page())
        self.channel.registerObject("bridge", self.bridge)
        self.browser.page().setWebChannel(self.channel)

        frontend_dir = self._frontend_dir()
        index_path = frontend_dir / "index.html"
        self.browser.load(QUrl.fromLocalFile(str(index_path)))

    @staticmethod
    def _frontend_dir() -> Path:
        if getattr(sys, "frozen", False):
            return Path(sys._MEIPASS) / "frontend"
        return Path(__file__).resolve().parents[2] / "frontend" / "dist"
