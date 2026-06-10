"""
MyNotes - Share Service
Handles sharing notes via email and other methods.
"""

import os
import logging
from pathlib import Path
from src.services.export_service import ExportService

logger = logging.getLogger(__name__)


class ShareService:
    """Service for sharing notes."""

    def __init__(self):
        self.export_service = ExportService()

    def share_via_email(self, note, format: str = "txt") -> bool:
        """Open default email client with note as attachment."""
        # Export first
        if format == "pdf":
            filepath = self.export_service.export_pdf(note)
        elif format == "docx":
            filepath = self.export_service.export_docx(note)
        elif format == "html":
            filepath = self.export_service.export_html(note)
        else:
            filepath = self.export_service.export_txt(note)

        subject = f"Note: {note.title}"
        body = f"Please find the attached note: {note.title}"

        # Use mailto: scheme to open email client
        import urllib.parse
        mailto = f"mailto:?subject={urllib.parse.quote(subject)}&body={urllib.parse.quote(body)}"

        try:
            import subprocess
            import sys
            if sys.platform == "win32":
                os.startfile(mailto)
            elif sys.platform == "darwin":
                subprocess.run(["open", mailto])
            else:
                subprocess.run(["xdg-open", mailto])
            return True
        except Exception as e:
            logger.error(f"Failed to open email client: {e}")
            return False

    def copy_to_clipboard(self, note) -> bool:
        """Copy note content to clipboard."""
        try:
            import pyperclip
            content = f"{note.title}\n\n{note.content}"
            pyperclip.copy(content)
            return True
        except Exception as e:
            logger.error(f"Clipboard error: {e}")
            return False

    def open_file_location(self, filepath: str):
        """Open the folder containing the exported file."""
        import subprocess
        import sys
        folder = str(Path(filepath).parent)
        try:
            if sys.platform == "win32":
                subprocess.run(["explorer", folder])
            elif sys.platform == "darwin":
                subprocess.run(["open", folder])
            else:
                subprocess.run(["xdg-open", folder])
        except Exception as e:
            logger.error(f"Failed to open folder: {e}")

    def export_and_share(self, note, format: str) -> str:
        """Export note and return file path for sharing."""
        exporters = {
            "txt": self.export_service.export_txt,
            "pdf": self.export_service.export_pdf,
            "docx": self.export_service.export_docx,
            "html": self.export_service.export_html,
            "md": self.export_service.export_markdown,
            "json": self.export_service.export_json,
        }
        exporter = exporters.get(format, self.export_service.export_txt)
        return exporter(note)
