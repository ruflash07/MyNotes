"""
MyNotes - Settings Dialog
Application settings with tabs for Theme, Backup, Security, etc.
"""

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QTabWidget, QWidget,
    QLabel, QComboBox, QCheckBox, QSpinBox, QPushButton, QLineEdit,
    QFontComboBox, QFrame, QGroupBox, QFormLayout, QFileDialog,
    QMessageBox, QSlider, QScrollArea,
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont
from src.models.settings_model import SettingsModel


class SettingsDialog(QDialog):
    """Application settings dialog."""

    theme_changed = pyqtSignal(str)
    settings_saved = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.settings = SettingsModel()
        self.setWindowTitle("Settings")
        self.setMinimumSize(580, 480)
        self.setModal(True)
        self._build_ui()
        self._load_settings()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Header
        header = QFrame()
        header.setStyleSheet("background: qlineargradient(x1:0,y1:0,x2:1,y2:1,stop:0 #6C63FF,stop:1 #A78BFA); padding: 20px;")
        header_layout = QVBoxLayout(header)
        title = QLabel("⚙️  Settings")
        title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        title.setStyleSheet("color: white; background: transparent;")
        header_layout.addWidget(title)
        layout.addWidget(header)

        # Tabs
        tabs = QTabWidget()
        tabs.setContentsMargins(16, 16, 16, 16)
        tabs.addTab(self._build_appearance_tab(), "🎨  Appearance")
        tabs.addTab(self._build_editor_tab(), "✏️  Editor")
        tabs.addTab(self._build_backup_tab(), "💾  Backup")
        tabs.addTab(self._build_security_tab(), "🔒  Security")
        tabs.addTab(self._build_about_tab(), "ℹ️  About")
        layout.addWidget(tabs)

        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.setContentsMargins(16, 8, 16, 16)
        btn_layout.addStretch()

        cancel_btn = QPushButton("Cancel")
        cancel_btn.setObjectName("icon_btn")
        cancel_btn.clicked.connect(self.reject)

        save_btn = QPushButton("Save Settings")
        save_btn.setObjectName("primary_btn")
        save_btn.clicked.connect(self._save)

        btn_layout.addWidget(cancel_btn)
        btn_layout.addWidget(save_btn)
        layout.addLayout(btn_layout)

    def _build_appearance_tab(self) -> QWidget:
        w = QWidget()
        layout = QFormLayout(w)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["Dark", "Light"])
        self.theme_combo.currentTextChanged.connect(
            lambda t: self.theme_changed.emit(t.lower())
        )
        layout.addRow("Theme:", self.theme_combo)

        self.lang_combo = QComboBox()
        self.lang_combo.addItems(["English", "Arabic (soon)", "French (soon)"])
        layout.addRow("Language:", self.lang_combo)

        return w

    def _build_editor_tab(self) -> QWidget:
        w = QWidget()
        layout = QFormLayout(w)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        self.font_combo = QFontComboBox()
        layout.addRow("Font Family:", self.font_combo)

        self.font_size_spin = QSpinBox()
        self.font_size_spin.setRange(8, 36)
        self.font_size_spin.setValue(14)
        layout.addRow("Font Size:", self.font_size_spin)

        self.auto_save_check = QCheckBox("Enable auto-save")
        self.auto_save_check.setChecked(True)
        layout.addRow("Auto Save:", self.auto_save_check)

        self.auto_save_interval = QSpinBox()
        self.auto_save_interval.setRange(5, 300)
        self.auto_save_interval.setValue(30)
        self.auto_save_interval.setSuffix(" seconds")
        layout.addRow("Save Interval:", self.auto_save_interval)

        self.word_count_check = QCheckBox("Show word count in status bar")
        self.word_count_check.setChecked(True)
        layout.addRow("Word Count:", self.word_count_check)

        return w

    def _build_backup_tab(self) -> QWidget:
        w = QWidget()
        layout = QFormLayout(w)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        self.auto_backup_check = QCheckBox("Enable automatic backups")
        self.auto_backup_check.setChecked(True)
        layout.addRow("Auto Backup:", self.auto_backup_check)

        self.backup_interval_combo = QComboBox()
        self.backup_interval_combo.addItems(["Every hour", "Every 6 hours",
                                              "Daily", "Weekly"])
        self.backup_interval_combo.setCurrentText("Daily")
        layout.addRow("Frequency:", self.backup_interval_combo)

        self.max_backups_spin = QSpinBox()
        self.max_backups_spin.setRange(1, 100)
        self.max_backups_spin.setValue(10)
        layout.addRow("Max Backups:", self.max_backups_spin)

        backup_now_btn = QPushButton("Create Backup Now")
        backup_now_btn.setObjectName("primary_btn")
        backup_now_btn.clicked.connect(self._do_backup_now)
        layout.addRow("Manual:", backup_now_btn)

        return w

    def _build_security_tab(self) -> QWidget:
        w = QWidget()
        layout = QFormLayout(w)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        self.password_edit = QLineEdit()
        self.password_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_edit.setPlaceholderText("Enter new password (blank to disable)")
        layout.addRow("App Password:", self.password_edit)

        self.confirm_password = QLineEdit()
        self.confirm_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.confirm_password.setPlaceholderText("Confirm password")
        layout.addRow("Confirm:", self.confirm_password)

        info = QLabel("Leave blank to disable password protection.")
        info.setStyleSheet("color: #8888B0; font-size: 11px;")
        layout.addRow("", info)

        return w

    def _build_about_tab(self) -> QWidget:
        w = QWidget()
        layout = QVBoxLayout(w)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(12)

        logo = QLabel("📝")
        logo.setFont(QFont("Segoe UI", 48))
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(logo)

        name_lbl = QLabel("My Notes")
        name_lbl.setFont(QFont("Segoe UI", 22, QFont.Weight.Bold))
        name_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(name_lbl)

        for text in ["Version 1.0.0", "© 2025 MyNotes Project",
                     "Built with Python & PyQt6",
                     "Your thoughts, beautifully organized."]:
            lbl = QLabel(text)
            lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            lbl.setStyleSheet("color: #8888B0;")
            layout.addWidget(lbl)

        return w

    def _load_settings(self):
        theme = self.settings.get("theme", "dark").capitalize()
        idx = self.theme_combo.findText(theme)
        if idx >= 0:
            self.theme_combo.setCurrentIndex(idx)

        font = self.settings.get("font_family", "Segoe UI")
        self.font_combo.setCurrentFont(self.font_combo.currentFont().__class__(font))

        self.font_size_spin.setValue(self.settings.get_int("font_size", 14))
        self.auto_save_check.setChecked(self.settings.get_bool("auto_save", True))
        self.auto_save_interval.setValue(self.settings.get_int("auto_save_interval", 30))
        self.word_count_check.setChecked(self.settings.get_bool("show_word_count", True))
        self.auto_backup_check.setChecked(self.settings.get_bool("auto_backup", True))
        self.max_backups_spin.setValue(self.settings.get_int("max_backups", 10))

    def _save(self):
        # Validate password
        pw = self.password_edit.text()
        if pw and pw != self.confirm_password.text():
            QMessageBox.warning(self, "Error", "Passwords do not match!")
            return

        self.settings.set("theme", self.theme_combo.currentText().lower())
        self.settings.set("font_family", self.font_combo.currentFont().family())
        self.settings.set("font_size", str(self.font_size_spin.value()))
        self.settings.set("auto_save", str(self.auto_save_check.isChecked()).lower())
        self.settings.set("auto_save_interval", str(self.auto_save_interval.value()))
        self.settings.set("show_word_count", str(self.word_count_check.isChecked()).lower())
        self.settings.set("auto_backup", str(self.auto_backup_check.isChecked()).lower())
        self.settings.set("max_backups", str(self.max_backups_spin.value()))

        if pw:
            from src.services.security_service import SecurityService
            SecurityService().set_password(pw)

        self.settings_saved.emit()
        self.accept()

    def _do_backup_now(self):
        try:
            from src.services.backup_service import BackupService
            path = BackupService().create_backup(is_auto=False)
            QMessageBox.information(self, "Backup Created", f"Backup saved to:\n{path}")
        except Exception as e:
            QMessageBox.critical(self, "Backup Failed", str(e))
