import sys
import os
from pathlib import Path

# Ensure src module can be imported cleanly
sys.path.insert(0, str(Path(__file__).resolve().parent))

from PySide6.QtWidgets import QApplication, QMessageBox
from PySide6.QtCore import Qt
from PySide6.QtGui import QGuiApplication

from src.utils.file_manager import FileManager
from src.database.db_manager import DatabaseManager
from src.ui.main_window import MainWindow
from src.ui.react_window import ReactMainWindow

def main():
    # Set modern Qt6 High-DPI scale factor rounding policy
    if hasattr(Qt, "HighDpiScaleFactorRoundingPolicy"):
        QGuiApplication.setHighDpiScaleFactorRoundingPolicy(
            Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
        )

    app = QApplication(sys.argv)
    app.setApplicationName("NEW PREMIER CNC Student Management System")
    app.setOrganizationName("NewPremierCNC")

    try:
        # Initialize File Manager (%LOCALAPPDATA%\NewPremierCNC\StudentData)
        file_manager = FileManager()
        
        # Initialize Database Manager
        db_manager = DatabaseManager(file_manager.db_path)

        # Launch the bundled React desktop UI when production assets are present.
        frontend_index = Path(__file__).resolve().parent / "frontend" / "dist" / "index.html"
        if getattr(sys, "frozen", False):
            frontend_index = Path(sys._MEIPASS) / "frontend" / "index.html"
        window = ReactMainWindow(db_manager, file_manager) if frontend_index.exists() else MainWindow(db_manager, file_manager)
        window.show()

        sys.exit(app.exec())
    except Exception as e:
        import traceback
        err_msg = f"Application Startup Error:\n{e}\n\n{traceback.format_exc()}"
        try:
            with open("crash_log.txt", "w") as f:
                f.write(err_msg)
        except Exception:
            pass
        print(err_msg)
        QMessageBox.critical(None, "Startup Error", err_msg)
        sys.exit(1)

if __name__ == "__main__":
    main()
