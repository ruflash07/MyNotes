"""
MyNotes - Application Entry Point
A beautiful, feature-rich note-taking application built with PyQt6.
"""

import sys
import os
import logging
from pathlib import Path

# Ensure we run from the project root
os.chdir(Path(__file__).parent)

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("mynotes.log", encoding="utf-8"),
    ],
)
logger = logging.getLogger(__name__)


def main():
    # Enable HiDPI support
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    app = QApplication(sys.argv)
    app.setApplicationName("My Notes")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("MyNotes")
    app.setStyle("Fusion")

    # Set default font
    font = QFont("Segoe UI", 13)
    font.setStyleStrategy(QFont.StyleStrategy.PreferAntialias)
    app.setFont(font)

    # Show splash screen
    from src.ui.splash_screen import SplashScreen
    splash = SplashScreen()
    splash.show()
    app.processEvents()

    # Initialize database
    from src.database.db_manager import DatabaseManager
    db = DatabaseManager()

    # Wait for splash to finish (~3 seconds)
    def launch_main():
        if not splash.is_ready():
            QTimer.singleShot(100, launch_main)
            return

        from src.ui.main_window import MainWindow
        window = MainWindow()
        window._build_menubar()
        window.show()
        splash.close()

        # Check first run
        from src.models.settings_model import SettingsModel
        settings = SettingsModel()
        if settings.get_bool("first_run", True):
            settings.set("first_run", "false")
            from PyQt6.QtWidgets import QMessageBox
            QMessageBox.information(
                window,
                "Welcome to My Notes! 🎉",
                "Welcome to My Notes!\n\n"
                "• Press Ctrl+N to create a new note\n"
                "• Press Ctrl+F to search notes\n"
                "• Press Ctrl+S to save\n"
                "• Press Ctrl+E to export\n"
                "• Use the sidebar to organize with categories\n\n"
                "Enjoy organizing your thoughts beautifully!"
            )

    QTimer.singleShot(100, launch_main)
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
