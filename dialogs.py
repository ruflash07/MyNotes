"""
MyNotes - Export, Share, and Import Dialogs
"""

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFileDialog, QMessageBox, QFrame, QGridLayout, QListWidget,
    QListWidgetItem, QProgressBar, QWidget, QComboBox,
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QFont


class ExportDialog(QDialog):
    """Dialog for exporting a note."""

    def __init__(self, note, parent=None):
        super().__init__(parent)
        self.note = note
        self.setWindowTitle("Export Note")
        self.setFixedSize(420, 400)
        self.setModal(True)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        title = QLabel(f"Export: {self.note.title[:40]}")
        title.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        layout.addWidget(title)

        subtitle = QLabel("Choose an export format:")
        subtitle.setStyleSheet("color: #8888B0;")
        layout.addWidget(subtitle)

        formats = [
            ("📄  Plain Text (.txt)", "txt", "Simple text format, universally compatible"),
            ("📑  PDF Document (.pdf)", "pdf", "Professional document format"),
            ("📝  Word Document (.docx)", "docx", "Microsoft Word format"),
            ("🌐  HTML Page (.html)", "html", "Web page format"),
            ("⬇️  Markdown (.md)", "md", "Markdown format for developers"),
            ("📦  JSON Data (.json)", "json", "Structured data format"),
        ]

        grid = QGridLayout()
        grid.setSpacing(8)
        for i, (label, fmt, tip) in enumerate(formats):
            btn = QPushButton(label)
            btn.setObjectName("nav_button")
            btn.setToolTip(tip)
            btn.setFixedHeight(44)
            btn.setFont(QFont("Segoe UI", 12))
            btn.clicked.connect(lambda _, f=fmt: self._export(f))
            grid.addWidget(btn, i // 2, i % 2)

        layout.addLayout(grid)
        layout.addStretch()

        cancel_btn = QPushButton("Cancel")
        cancel_btn.setObjectName("icon_btn")
        cancel_btn.clicked.connect(self.reject)
        layout.addWidget(cancel_btn, alignment=Qt.AlignmentFlag.AlignRight)

    def _export(self, fmt: str):
        from src.services.export_service import ExportService
        service = ExportService()

        # Ask for save location
        filter_map = {
            "txt": "Text Files (*.txt)",
            "pdf": "PDF Files (*.pdf)",
            "docx": "Word Documents (*.docx)",
            "html": "HTML Files (*.html)",
            "md": "Markdown Files (*.md)",
            "json": "JSON Files (*.json)",
        }
        filepath, _ = QFileDialog.getSaveFileName(
            self, "Save File", f"{self.note.title or 'note'}.{fmt}",
            filter_map.get(fmt, "All Files (*)")
        )
        if not filepath:
            return

        try:
            exporters = {
                "txt": service.export_txt,
                "pdf": service.export_pdf,
                "docx": service.export_docx,
                "html": service.export_html,
                "md": service.export_markdown,
                "json": service.export_json,
            }
            path = exporters[fmt](self.note, filepath)
            QMessageBox.information(self, "Export Successful",
                                    f"Note exported successfully!\n\n{path}")
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "Export Failed", f"Export failed:\n{str(e)}")


class ShareDialog(QDialog):
    """Dialog for sharing a note."""

    def __init__(self, note, parent=None):
        super().__init__(parent)
        self.note = note
        self.setWindowTitle("Share Note")
        self.setFixedSize(380, 360)
        self.setModal(True)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        title = QLabel("Share Note")
        title.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        layout.addWidget(title)

        options = [
            ("📧  Email as TXT", self._email_txt),
            ("📧  Email as PDF", self._email_pdf),
            ("📋  Copy to Clipboard", self._copy_clipboard),
            ("💾  Export & Share (Choose Format)", self._export_share),
            ("📂  Open Exports Folder", self._open_exports),
        ]

        for label, callback in options:
            btn = QPushButton(label)
            btn.setObjectName("nav_button")
            btn.setFixedHeight(44)
            btn.setFont(QFont("Segoe UI", 12))
            btn.clicked.connect(callback)
            layout.addWidget(btn)

        layout.addStretch()

        cancel_btn = QPushButton("Close")
        cancel_btn.setObjectName("icon_btn")
        cancel_btn.clicked.connect(self.reject)
        layout.addWidget(cancel_btn, alignment=Qt.AlignmentFlag.AlignRight)

    def _email_txt(self):
        from src.services.share_service import ShareService
        if ShareService().share_via_email(self.note, "txt"):
            QMessageBox.information(self, "Email", "Email client opened!")
        self.accept()

    def _email_pdf(self):
        from src.services.share_service import ShareService
        if ShareService().share_via_email(self.note, "pdf"):
            QMessageBox.information(self, "Email", "Email client opened with PDF!")
        self.accept()

    def _copy_clipboard(self):
        from src.services.share_service import ShareService
        if ShareService().copy_to_clipboard(self.note):
            QMessageBox.information(self, "Copied", "Note copied to clipboard!")
        self.accept()

    def _export_share(self):
        dlg = ExportDialog(self.note, self)
        dlg.exec()
        self.accept()

    def _open_exports(self):
        import os
        from pathlib import Path
        exports_dir = Path("exports")
        exports_dir.mkdir(exist_ok=True)
        from src.services.share_service import ShareService
        ShareService().open_file_location(str(exports_dir / "placeholder"))
        self.accept()


class ImportDialog(QDialog):
    """Dialog for importing notes."""

    import_complete = pyqtSignal(int)  # number of notes imported

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Import Notes")
        self.setFixedSize(420, 340)
        self.setModal(True)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        title = QLabel("Import Notes")
        title.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        layout.addWidget(title)

        info = QLabel("Import notes from files. Supported formats:\nTXT, PDF, DOCX, Markdown, HTML, JSON")
        info.setStyleSheet("color: #8888B0;")
        info.setWordWrap(True)
        layout.addWidget(info)

        import_btn = QPushButton("📂  Choose File(s) to Import")
        import_btn.setObjectName("primary_btn")
        import_btn.setFixedHeight(46)
        import_btn.setFont(QFont("Segoe UI", 13))
        import_btn.clicked.connect(self._choose_files)
        layout.addWidget(import_btn)

        import_json_btn = QPushButton("📦  Import from JSON Backup")
        import_json_btn.setObjectName("nav_button")
        import_json_btn.setFixedHeight(44)
        import_json_btn.setFont(QFont("Segoe UI", 12))
        import_json_btn.clicked.connect(self._import_json_backup)
        layout.addWidget(import_json_btn)

        self.status_lbl = QLabel("")
        self.status_lbl.setStyleSheet("color: #43B89C; font-size: 12px;")
        layout.addWidget(self.status_lbl)

        layout.addStretch()

        cancel_btn = QPushButton("Close")
        cancel_btn.setObjectName("icon_btn")
        cancel_btn.clicked.connect(self.accept)
        layout.addWidget(cancel_btn, alignment=Qt.AlignmentFlag.AlignRight)

    def _choose_files(self):
        filepaths, _ = QFileDialog.getOpenFileNames(
            self, "Import Notes",
            filter="Supported Files (*.txt *.md *.markdown *.json *.pdf *.docx *.html *.htm)"
                   ";;All Files (*)"
        )
        if not filepaths:
            return
        self._do_import(filepaths)

    def _import_json_backup(self):
        filepath, _ = QFileDialog.getOpenFileName(
            self, "Import JSON Backup", filter="JSON Files (*.json)"
        )
        if filepath:
            self._do_import([filepath])

    def _do_import(self, filepaths):
        from src.services.import_service import ImportService
        from src.models.note_model import NoteModel, Note
        from src.models.category_model import TagModel

        import_service = ImportService()
        note_model = NoteModel()
        tag_model = TagModel()
        total = 0

        for filepath in filepaths:
            try:
                notes_data = import_service.import_file(filepath)
                for data in notes_data:
                    note = Note(
                        title=data.get("title", "Imported Note"),
                        content=data.get("content", ""),
                        content_html=data.get("content_html", ""),
                    )
                    # Calculate stats
                    text = note.content or ""
                    note.word_count = len(text.split()) if text.strip() else 0
                    note.char_count = len(text)
                    note.reading_time = max(1, note.word_count // 200)
                    note_id = note_model.create(note)

                    # Add tags
                    for tag_name in data.get("tags", []):
                        tag_id = tag_model.get_or_create(tag_name)
                        note_model.add_tag(note_id, tag_id)

                    total += 1
            except Exception as e:
                QMessageBox.warning(self, "Import Error",
                                    f"Failed to import {filepath}:\n{str(e)}")

        if total > 0:
            self.status_lbl.setText(f"✓ Successfully imported {total} note(s)!")
            self.import_complete.emit(total)


class BackupManagerDialog(QDialog):
    """Dialog for managing backups."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Backup Manager")
        self.setMinimumSize(560, 440)
        self.setModal(True)
        self._build_ui()
        self._load_backups()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        # Header
        header_layout = QHBoxLayout()
        title = QLabel("💾  Backup Manager")
        title.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        header_layout.addWidget(title)
        header_layout.addStretch()
        create_btn = QPushButton("Create Backup")
        create_btn.setObjectName("primary_btn")
        create_btn.clicked.connect(self._create_backup)
        header_layout.addWidget(create_btn)
        layout.addLayout(header_layout)

        # Backup list
        self.backup_list = QListWidget()
        layout.addWidget(self.backup_list)

        # Buttons
        btn_layout = QHBoxLayout()
        restore_btn = QPushButton("Restore Selected")
        restore_btn.setObjectName("primary_btn")
        restore_btn.clicked.connect(self._restore_selected)

        delete_btn = QPushButton("Delete Selected")
        delete_btn.setObjectName("danger_btn")
        delete_btn.clicked.connect(self._delete_selected)

        btn_layout.addWidget(restore_btn)
        btn_layout.addWidget(delete_btn)
        btn_layout.addStretch()
        close_btn = QPushButton("Close")
        close_btn.setObjectName("icon_btn")
        close_btn.clicked.connect(self.accept)
        btn_layout.addWidget(close_btn)
        layout.addLayout(btn_layout)

    def _load_backups(self):
        from src.services.backup_service import BackupService
        service = BackupService()
        backups = service.get_backup_list()
        self.backup_list.clear()
        self._backups = backups
        for backup in backups:
            size_str = service.get_backup_size_str(backup.get("file_size", 0))
            auto_tag = "AUTO" if backup.get("is_auto") else "MANUAL"
            date_str = str(backup.get("created_at", ""))[:16]
            notes = backup.get("note_count", 0)
            item = QListWidgetItem(
                f"[{auto_tag}]  {date_str}  —  {notes} notes  —  {size_str}"
            )
            item.setData(Qt.ItemDataRole.UserRole, backup.get("file_path", ""))
            self.backup_list.addItem(item)

    def _create_backup(self):
        from src.services.backup_service import BackupService
        try:
            path = BackupService().create_backup(is_auto=False)
            QMessageBox.information(self, "Backup Created", f"Backup created:\n{path}")
            self._load_backups()
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    def _restore_selected(self):
        item = self.backup_list.currentItem()
        if not item:
            QMessageBox.information(self, "Select Backup", "Please select a backup to restore.")
            return
        path = item.data(Qt.ItemDataRole.UserRole)
        reply = QMessageBox.question(
            self, "Restore Backup",
            "This will replace your current data with the backup.\n\nContinue?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            try:
                from src.services.backup_service import BackupService
                BackupService().restore_backup(path)
                QMessageBox.information(self, "Restored",
                                        "Backup restored. Please restart the application.")
            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))

    def _delete_selected(self):
        item = self.backup_list.currentItem()
        if not item:
            return
        path = item.data(Qt.ItemDataRole.UserRole)
        reply = QMessageBox.question(
            self, "Delete Backup", "Delete this backup permanently?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            from src.services.backup_service import BackupService
            BackupService().delete_backup(path)
            self._load_backups()


class PasswordDialog(QDialog):
    """Dialog for entering note password."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("🔒  Password Required")
        self.setFixedSize(340, 200)
        self.setModal(True)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        lbl = QLabel("This note is locked. Enter password to view:")
        lbl.setWordWrap(True)
        layout.addWidget(lbl)

        self.pwd_edit = QLineEdit()
        self.pwd_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.pwd_edit.setPlaceholderText("Enter password...")
        self.pwd_edit.returnPressed.connect(self.accept)
        layout.addWidget(self.pwd_edit)

        btn_layout = QHBoxLayout()
        cancel_btn = QPushButton("Cancel")
        cancel_btn.setObjectName("icon_btn")
        cancel_btn.clicked.connect(self.reject)
        ok_btn = QPushButton("Unlock")
        ok_btn.setObjectName("primary_btn")
        ok_btn.clicked.connect(self.accept)
        btn_layout.addStretch()
        btn_layout.addWidget(cancel_btn)
        btn_layout.addWidget(ok_btn)
        layout.addLayout(btn_layout)

    def get_password(self) -> str:
        return self.pwd_edit.text()
