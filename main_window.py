"""
MyNotes - Main Window
The primary application window with sidebar, note list, and editor.
"""

import logging
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QSplitter,
    QLabel, QPushButton, QLineEdit, QListWidget, QListWidgetItem,
    QScrollArea, QFrame, QMenu, QMessageBox, QInputDialog,
    QSizePolicy, QToolButton, QColorDialog,
)
from PyQt6.QtCore import Qt, QTimer, QSize, QPropertyAnimation, QEasingCurve
from PyQt6.QtGui import QFont, QIcon, QAction, QKeySequence, QColor

from src.ui.themes import get_theme
from src.ui.rich_text_editor import RichTextEditor
from src.ui.note_card_widget import NoteCardWidget
from src.controllers.notes_controller import NotesController
from src.models.settings_model import SettingsModel
from src.models.category_model import CategoryModel, TagModel

logger = logging.getLogger(__name__)


class MainWindow(QMainWindow):
    """Main application window."""

    def __init__(self):
        super().__init__()
        self.settings = SettingsModel()
        self.controller = NotesController()
        self.category_model = CategoryModel()
        self.tag_model = TagModel()
        self._current_note = None
        self._note_cards = {}

        self.setWindowTitle("My Notes")
        self.setMinimumSize(1100, 680)
        self.resize(1280, 760)

        self._build_ui()
        self._connect_signals()
        self._apply_theme()
        self._setup_shortcuts()
        self._load_categories()
        self.controller.load_notes()

    # ── UI Building ───────────────────────────────────────────────────────

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Sidebar | NoteList | Editor
        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setChildrenCollapsible(False)
        splitter.addWidget(self._build_sidebar())
        splitter.addWidget(self._build_note_list_panel())
        splitter.addWidget(self._build_editor_panel())
        splitter.setSizes([240, 300, 740])
        splitter.setHandleWidth(1)

        main_layout.addWidget(splitter)

    def _build_sidebar(self) -> QWidget:
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(240)
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Header / Logo
        header = QFrame()
        header.setObjectName("sidebar_header")
        h_layout = QHBoxLayout(header)
        h_layout.setContentsMargins(16, 16, 16, 16)
        logo = QLabel("📝")
        logo.setFont(QFont("Segoe UI", 22))
        title = QVBoxLayout()
        app_name = QLabel("My Notes")
        app_name.setObjectName("app_title")
        app_name.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        tagline = QLabel("Your thoughts organized")
        tagline.setObjectName("app_subtitle")
        tagline.setFont(QFont("Segoe UI", 9))
        title.addWidget(app_name)
        title.addWidget(tagline)
        h_layout.addWidget(logo)
        h_layout.addLayout(title)
        layout.addWidget(header)

        # New Note Button
        new_btn = QPushButton("  ＋  New Note")
        new_btn.setObjectName("primary_btn")
        new_btn.setFont(QFont("Segoe UI", 12, QFont.Weight.DemiBold))
        new_btn.setFixedHeight(40)
        new_btn.setContentsMargins(8, 4, 8, 4)
        new_btn.clicked.connect(self.controller.create_note)
        lm = QHBoxLayout()
        lm.setContentsMargins(12, 10, 12, 6)
        lm.addWidget(new_btn)
        layout.addLayout(lm)

        # Nav buttons
        nav_items = [
            ("🏠", "All Notes", "all"),
            ("⭐", "Favorites", "favorites"),
            ("🕐", "Recent", "recent"),
            ("📦", "Archived", "archived"),
            ("🗑️", "Trash", "trash"),
        ]
        self._nav_buttons = {}
        for icon, label, key in nav_items:
            btn = self._make_nav_btn(f"{icon}  {label}", key)
            layout.addWidget(btn)
            self._nav_buttons[key] = btn

        # Categories section
        cat_header = QHBoxLayout()
        cat_header.setContentsMargins(16, 14, 12, 4)
        cat_lbl = QLabel("CATEGORIES")
        cat_lbl.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        cat_lbl.setStyleSheet("color: #4A4A78; letter-spacing: 1px;")
        add_cat_btn = QPushButton("+")
        add_cat_btn.setObjectName("icon_btn")
        add_cat_btn.setFixedSize(22, 22)
        add_cat_btn.setToolTip("Add Category")
        add_cat_btn.clicked.connect(self._add_category)
        cat_header.addWidget(cat_lbl)
        cat_header.addStretch()
        cat_header.addWidget(add_cat_btn)
        layout.addLayout(cat_header)

        self._categories_container = QVBoxLayout()
        self._categories_container.setSpacing(0)
        layout.addLayout(self._categories_container)

        # Tags section
        tag_header = QHBoxLayout()
        tag_header.setContentsMargins(16, 14, 12, 4)
        tag_lbl = QLabel("TAGS")
        tag_lbl.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        tag_lbl.setStyleSheet("color: #4A4A78; letter-spacing: 1px;")
        tag_header.addWidget(tag_lbl)
        layout.addLayout(tag_header)

        self._tags_container = QVBoxLayout()
        self._tags_container.setSpacing(0)
        layout.addLayout(self._tags_container)

        layout.addStretch()

        # Bottom settings button
        settings_btn = self._make_nav_btn("⚙️  Settings", "settings")
        settings_btn.clicked.disconnect()
        settings_btn.clicked.connect(self._open_settings)
        layout.addWidget(settings_btn)

        # Theme toggle
        self._theme_btn = QPushButton("🌙  Dark Mode")
        self._theme_btn.setObjectName("nav_button")
        self._theme_btn.setFont(QFont("Segoe UI", 12))
        self._theme_btn.setFixedHeight(40)
        self._theme_btn.clicked.connect(self._toggle_theme)
        layout.addWidget(self._theme_btn)

        return sidebar

    def _make_nav_btn(self, label: str, key: str) -> QPushButton:
        btn = QPushButton(label)
        btn.setObjectName("nav_button")
        btn.setFont(QFont("Segoe UI", 12))
        btn.setFixedHeight(40)
        btn.clicked.connect(lambda _, k=key: self._on_nav_click(k))
        return btn

    def _build_note_list_panel(self) -> QWidget:
        panel = QFrame()
        panel.setObjectName("note_list_panel")
        panel.setMinimumWidth(260)
        panel.setMaximumWidth(360)
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Header
        header = QFrame()
        header.setObjectName("panel_header")
        header.setFixedHeight(56)
        h_layout = QHBoxLayout(header)
        h_layout.setContentsMargins(12, 8, 12, 8)

        self._panel_title = QLabel("All Notes")
        self._panel_title.setObjectName("panel_title")
        self._panel_title.setFont(QFont("Segoe UI", 15, QFont.Weight.Bold))
        self._note_count_lbl = QLabel("0")
        self._note_count_lbl.setStyleSheet("color: #6C63FF; font-size: 12px;")

        h_layout.addWidget(self._panel_title)
        h_layout.addWidget(self._note_count_lbl)
        h_layout.addStretch()

        sort_btn = QPushButton("↕")
        sort_btn.setObjectName("icon_btn")
        sort_btn.setFixedSize(28, 28)
        sort_btn.setToolTip("Sort notes")
        h_layout.addWidget(sort_btn)

        layout.addWidget(header)

        # Search
        search_container = QFrame()
        search_container.setFixedHeight(48)
        s_layout = QHBoxLayout(search_container)
        s_layout.setContentsMargins(10, 8, 10, 8)

        self._search_bar = QLineEdit()
        self._search_bar.setObjectName("search_bar")
        self._search_bar.setPlaceholderText("🔍  Search notes...")
        self._search_bar.setFixedHeight(32)
        self._search_bar.textChanged.connect(self._on_search)
        s_layout.addWidget(self._search_bar)
        layout.addWidget(search_container)

        # Note list scroll area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setFrameShape(QFrame.Shape.NoFrame)

        self._notes_container = QWidget()
        self._notes_layout = QVBoxLayout(self._notes_container)
        self._notes_layout.setContentsMargins(0, 4, 0, 4)
        self._notes_layout.setSpacing(2)
        self._notes_layout.addStretch()

        scroll.setWidget(self._notes_container)
        layout.addWidget(scroll)

        return panel

    def _build_editor_panel(self) -> QWidget:
        container = QWidget()
        container.setObjectName("editor_panel")
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Editor toolbar (top bar with note actions)
        self._note_actions_bar = QFrame()
        self._note_actions_bar.setObjectName("editor_toolbar")
        self._note_actions_bar.setFixedHeight(44)
        bar_layout = QHBoxLayout(self._note_actions_bar)
        bar_layout.setContentsMargins(12, 6, 12, 6)
        bar_layout.setSpacing(4)

        def action_btn(icon, tip, callback):
            btn = QPushButton(icon)
            btn.setObjectName("icon_btn")
            btn.setToolTip(tip)
            btn.setFixedSize(32, 32)
            btn.clicked.connect(callback)
            return btn

        self._pin_btn = action_btn("📌", "Pin/Unpin", self._toggle_pin)
        self._fav_btn = action_btn("⭐", "Favorite", self._toggle_favorite)
        self._lock_btn = action_btn("🔒", "Lock Note", self._toggle_lock)
        self._archive_btn = action_btn("📦", "Archive", self._toggle_archive)
        self._export_btn = action_btn("📤", "Export Note", self._export_note)
        self._share_btn = action_btn("🔗", "Share Note", self._share_note)
        self._dup_btn = action_btn("📋", "Duplicate", self._duplicate_note)
        self._hist_btn = action_btn("🕐", "Version History", self._show_history)
        self._del_btn = action_btn("🗑️", "Delete Note", self._delete_note)

        for btn in (self._pin_btn, self._fav_btn, self._lock_btn):
            bar_layout.addWidget(btn)

        bar_layout.addWidget(self._make_sep())

        for btn in (self._export_btn, self._share_btn):
            bar_layout.addWidget(btn)

        bar_layout.addWidget(self._make_sep())

        for btn in (self._archive_btn, self._dup_btn, self._hist_btn):
            bar_layout.addWidget(btn)

        bar_layout.addStretch()
        bar_layout.addWidget(self._del_btn)

        layout.addWidget(self._note_actions_bar)

        # Rich text editor
        self._editor = RichTextEditor()
        layout.addWidget(self._editor)

        # Empty state
        self._empty_state = QWidget()
        empty_layout = QVBoxLayout(self._empty_state)
        empty_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        empty_icon = QLabel("📝")
        empty_icon.setFont(QFont("Segoe UI", 56))
        empty_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        empty_title = QLabel("Select a note to edit")
        empty_title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        empty_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        empty_sub = QLabel("Or create a new note with the button in the sidebar")
        empty_sub.setAlignment(Qt.AlignmentFlag.AlignCenter)
        empty_sub.setStyleSheet("color: #6868A0;")
        empty_layout.addWidget(empty_icon)
        empty_layout.addWidget(empty_title)
        empty_layout.addWidget(empty_sub)

        layout.addWidget(self._empty_state)

        self._editor.hide()

        return container

    def _make_sep(self) -> QFrame:
        f = QFrame()
        f.setFrameShape(QFrame.Shape.VLine)
        f.setObjectName("toolbar_separator")
        f.setFixedHeight(24)
        return f

    # ── Signals ───────────────────────────────────────────────────────────

    def _connect_signals(self):
        self.controller.notes_loaded.connect(self._on_notes_loaded)
        self.controller.note_selected.connect(self._on_note_selected)
        self.controller.note_created.connect(lambda n: self.controller.select_note(n.id))
        self.controller.note_deleted.connect(self._on_note_deleted)
        self.controller.status_message.connect(self._show_status)
        self.controller.categories_changed.connect(self._load_categories)
        self._editor.content_changed.connect(self._on_editor_changed)
        self._editor.title_changed.connect(self._on_title_changed)
        self._editor.word_count_changed.connect(
            lambda w, c, r: self._on_word_count(w, c, r)
        )

    # ── Slots ─────────────────────────────────────────────────────────────

    def _on_notes_loaded(self, notes):
        # Clear existing cards
        for card in self._note_cards.values():
            card.deleteLater()
        self._note_cards.clear()

        # Remove all items from layout except stretch
        while self._notes_layout.count() > 1:
            item = self._notes_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        self._note_count_lbl.setText(str(len(notes)))

        if not notes:
            no_lbl = QLabel("No notes found")
            no_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            no_lbl.setStyleSheet("color: #4A4A78; padding: 24px;")
            self._notes_layout.insertWidget(0, no_lbl)
            return

        for i, note in enumerate(notes):
            card = NoteCardWidget(note)
            card.clicked.connect(lambda nid: self.controller.select_note(nid))
            card.context_menu_requested.connect(self._show_note_context_menu)
            self._note_cards[note.id] = card
            self._notes_layout.insertWidget(i, card)

        # Highlight current
        if self._current_note:
            card = self._note_cards.get(self._current_note.id)
            if card:
                card.set_selected(True)

    def _on_note_selected(self, note):
        # Deselect previous
        if self._current_note:
            old_card = self._note_cards.get(self._current_note.id)
            if old_card:
                old_card.set_selected(False)

        self._current_note = note

        # Show editor
        self._empty_state.hide()
        self._editor.show()
        self._note_actions_bar.show()

        # Check lock
        if note.is_locked:
            from src.ui.dialogs import PasswordDialog
            from src.services.security_service import SecurityService
            dlg = PasswordDialog(self)
            if dlg.exec() != dlg.DialogCode.Accepted:
                return
            if not SecurityService().verify_note_access(dlg.get_password()):
                QMessageBox.warning(self, "Wrong Password", "Incorrect password.")
                return

        self._editor.load_note(note)
        self._update_action_buttons(note)

        card = self._note_cards.get(note.id)
        if card:
            card.set_selected(True)

    def _on_note_deleted(self, note_id):
        if self._current_note and self._current_note.id == note_id:
            self._current_note = None
            self._editor.hide()
            self._empty_state.show()

    def _on_editor_changed(self):
        if not self._current_note:
            return
        words, chars, reading = self._editor.get_stats()
        self.controller.schedule_auto_save(
            self._current_note.id,
            self._editor.get_title(),
            self._editor.get_plain_text(),
            self._editor.get_html(),
            words, chars, reading,
        )
        self._editor.on_saved()

    def _on_title_changed(self, title):
        if self._current_note:
            card = self._note_cards.get(self._current_note.id)
            if card:
                card.title_label.setText(title or "Untitled")

    def _on_word_count(self, w, c, r):
        pass  # handled by editor status bar

    def _on_search(self, query: str):
        self.controller.search(query)

    def _on_nav_click(self, key: str):
        filter_map = {
            "all": ("All Notes", "all"),
            "favorites": ("Favorites", "favorites"),
            "recent": ("Recent", "recent"),
            "archived": ("Archived", "archived"),
            "trash": ("Trash", "trash"),
        }
        if key in filter_map:
            title, f = filter_map[key]
            self._panel_title.setText(title)
            self.controller.set_filter(f)
            # Update active state
            for k, btn in self._nav_buttons.items():
                btn.setProperty("active", "true" if k == key else "false")
                btn.style().unpolish(btn)
                btn.style().polish(btn)

    # ── Note Actions ──────────────────────────────────────────────────────

    def _save_current(self):
        if not self._current_note:
            return
        words, chars, reading = self._editor.get_stats()
        self.controller.save_note(
            self._current_note.id,
            self._editor.get_title(),
            self._editor.get_plain_text(),
            self._editor.get_html(),
            words, chars, reading,
        )

    def _toggle_pin(self):
        if self._current_note:
            new_state = not self._current_note.is_pinned
            self.controller.pin_note(self._current_note.id, new_state)
            self._current_note.is_pinned = new_state
            self._update_action_buttons(self._current_note)

    def _toggle_favorite(self):
        if self._current_note:
            new_state = not self._current_note.is_favorite
            self.controller.favorite_note(self._current_note.id, new_state)
            self._current_note.is_favorite = new_state
            self._update_action_buttons(self._current_note)

    def _toggle_lock(self):
        if not self._current_note:
            return
        from src.services.security_service import SecurityService
        if not self._current_note.is_locked:
            # Lock it
            SecurityService().set_note_lock(self._current_note.id, True)
            self._current_note.is_locked = True
            self._show_status("Note locked 🔒")
        else:
            # Unlock requires password
            from src.ui.dialogs import PasswordDialog
            dlg = PasswordDialog(self)
            if dlg.exec() == dlg.DialogCode.Accepted:
                if SecurityService().verify_note_access(dlg.get_password()):
                    SecurityService().set_note_lock(self._current_note.id, False)
                    self._current_note.is_locked = False
                    self._show_status("Note unlocked 🔓")
                else:
                    QMessageBox.warning(self, "Error", "Wrong password.")
        self._update_action_buttons(self._current_note)

    def _toggle_archive(self):
        if self._current_note:
            new_state = not self._current_note.is_archived
            self.controller.archive_note(self._current_note.id, new_state)

    def _delete_note(self):
        if not self._current_note:
            return
        if self._current_note.is_trashed:
            reply = QMessageBox.question(self, "Delete Permanently",
                "Delete this note permanently? This cannot be undone.",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            if reply == QMessageBox.StandardButton.Yes:
                self.controller.delete_note(self._current_note.id, permanent=True)
        else:
            self.controller.delete_note(self._current_note.id, permanent=False)

    def _duplicate_note(self):
        if self._current_note:
            self._save_current()
            self.controller.duplicate_note(self._current_note.id)

    def _export_note(self):
        if not self._current_note:
            return
        self._save_current()
        note = self.controller.note_model.get_by_id(self._current_note.id)
        from src.ui.dialogs import ExportDialog
        ExportDialog(note, self).exec()

    def _share_note(self):
        if not self._current_note:
            return
        self._save_current()
        note = self.controller.note_model.get_by_id(self._current_note.id)
        from src.ui.dialogs import ShareDialog
        ShareDialog(note, self).exec()

    def _show_history(self):
        if not self._current_note:
            return
        versions = self.controller.get_note_versions(self._current_note.id)
        if not versions:
            QMessageBox.information(self, "Version History",
                                    "No previous versions found for this note.")
            return
        history_text = "\n".join(
            f"Version {v['version']} — {str(v['saved_at'])[:16]}: {v['title']}"
            for v in versions[:20]
        )
        QMessageBox.information(self, "Version History", history_text)

    def _update_action_buttons(self, note):
        self._pin_btn.setText("📌" if not note.is_pinned else "📍")
        self._pin_btn.setToolTip("Unpin" if note.is_pinned else "Pin")
        self._fav_btn.setText("⭐" if not note.is_favorite else "🌟")
        self._lock_btn.setText("🔒" if not note.is_locked else "🔓")
        self._archive_btn.setText("📦" if not note.is_archived else "📂")

    # ── Context Menu ──────────────────────────────────────────────────────

    def _show_note_context_menu(self, note_id: int, pos):
        note = self.controller.note_model.get_by_id(note_id)
        if not note:
            return
        menu = QMenu(self)
        menu.addAction("✏️  Edit", lambda: self.controller.select_note(note_id))
        menu.addAction("📋  Duplicate", lambda: self.controller.duplicate_note(note_id))
        menu.addSeparator()
        if note.is_pinned:
            menu.addAction("📍  Unpin", lambda: self.controller.pin_note(note_id, False))
        else:
            menu.addAction("📌  Pin", lambda: self.controller.pin_note(note_id, True))
        if note.is_favorite:
            menu.addAction("🌟  Remove Favorite", lambda: self.controller.favorite_note(note_id, False))
        else:
            menu.addAction("⭐  Add to Favorites", lambda: self.controller.favorite_note(note_id, True))
        menu.addSeparator()
        menu.addAction("📤  Export", lambda: self._export_by_id(note_id))
        menu.addAction("🔗  Share", lambda: self._share_by_id(note_id))
        menu.addSeparator()
        if note.is_trashed:
            menu.addAction("♻️  Restore", lambda: self.controller.restore_note(note_id))
            menu.addAction("❌  Delete Permanently",
                           lambda: self.controller.delete_note(note_id, permanent=True))
        else:
            menu.addAction("🗑️  Move to Trash",
                           lambda: self.controller.delete_note(note_id, permanent=False))
        menu.exec(pos)

    def _export_by_id(self, note_id):
        note = self.controller.note_model.get_by_id(note_id)
        if note:
            from src.ui.dialogs import ExportDialog
            ExportDialog(note, self).exec()

    def _share_by_id(self, note_id):
        note = self.controller.note_model.get_by_id(note_id)
        if note:
            from src.ui.dialogs import ShareDialog
            ShareDialog(note, self).exec()

    # ── Categories ────────────────────────────────────────────────────────

    def _load_categories(self):
        # Clear
        while self._categories_container.count():
            item = self._categories_container.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        while self._tags_container.count():
            item = self._tags_container.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        categories = self.category_model.get_all()
        for cat in categories:
            btn = QPushButton(f"●  {cat.name}  ({cat.note_count})")
            btn.setObjectName("nav_button")
            btn.setFont(QFont("Segoe UI", 12))
            btn.setFixedHeight(36)
            btn.setStyleSheet(f"color: {cat.color};")
            btn.clicked.connect(
                lambda _, cid=cat.id, cn=cat.name: self._on_category_click(cid, cn)
            )
            self._categories_container.addWidget(btn)

        tags = self.tag_model.get_all()
        for tag in tags[:8]:
            btn = QPushButton(f"#  {tag.name}")
            btn.setObjectName("nav_button")
            btn.setFont(QFont("Segoe UI", 11))
            btn.setFixedHeight(32)
            self._tags_container.addWidget(btn)

    def _on_category_click(self, cat_id: int, cat_name: str):
        self._panel_title.setText(cat_name)
        self.controller.set_filter("category", category_id=cat_id)

    def _add_category(self):
        name, ok = QInputDialog.getText(self, "New Category", "Category name:")
        if ok and name.strip():
            self.controller.create_category(name.strip())

    # ── Settings & Theme ──────────────────────────────────────────────────

    def _open_settings(self):
        from src.ui.settings_dialog import SettingsDialog
        dlg = SettingsDialog(self)
        dlg.theme_changed.connect(self._apply_theme)
        dlg.settings_saved.connect(self._apply_theme)
        dlg.exec()

    def _toggle_theme(self):
        current = self.settings.get("theme", "dark")
        new_theme = "light" if current == "dark" else "dark"
        self.settings.set("theme", new_theme)
        self._apply_theme()

    def _apply_theme(self, theme=None):
        theme = theme or self.settings.get("theme", "dark")
        self.settings.set("theme", theme)
        stylesheet = get_theme(theme)
        self.setStyleSheet(stylesheet)
        if theme == "dark":
            self._theme_btn.setText("🌙  Dark Mode")
        else:
            self._theme_btn.setText("☀️  Light Mode")

    # ── Shortcuts ─────────────────────────────────────────────────────────

    def _setup_shortcuts(self):
        QAction("New Note", self, shortcut=QKeySequence("Ctrl+N"),
                triggered=self.controller.create_note).setParent(self)
        QAction("Save Note", self, shortcut=QKeySequence("Ctrl+S"),
                triggered=self._save_current).setParent(self)
        QAction("Search", self, shortcut=QKeySequence("Ctrl+F"),
                triggered=lambda: self._search_bar.setFocus()).setParent(self)
        QAction("Settings", self, shortcut=QKeySequence("Ctrl+,"),
                triggered=self._open_settings).setParent(self)
        QAction("Export", self, shortcut=QKeySequence("Ctrl+E"),
                triggered=self._export_note).setParent(self)
        QAction("Import", self, shortcut=QKeySequence("Ctrl+I"),
                triggered=self._open_import).setParent(self)
        QAction("Backup", self, shortcut=QKeySequence("Ctrl+B"),
                triggered=self._open_backup).setParent(self)
        QAction("Delete Note", self, shortcut=QKeySequence("Delete"),
                triggered=self._delete_note).setParent(self)

    def _open_import(self):
        from src.ui.dialogs import ImportDialog
        dlg = ImportDialog(self)
        dlg.import_complete.connect(lambda n: (
            self._show_status(f"Imported {n} note(s)"),
            self.controller.load_notes(),
        ))
        dlg.exec()

    def _open_backup(self):
        from src.ui.dialogs import BackupManagerDialog
        BackupManagerDialog(self).exec()

    # ── Menubar ───────────────────────────────────────────────────────────

    def _build_menubar(self):
        menubar = self.menuBar()
        file_menu = menubar.addMenu("File")
        file_menu.addAction("New Note", self.controller.create_note, "Ctrl+N")
        file_menu.addAction("Save", self._save_current, "Ctrl+S")
        file_menu.addSeparator()
        file_menu.addAction("Import", self._open_import, "Ctrl+I")
        file_menu.addAction("Export", self._export_note, "Ctrl+E")
        file_menu.addSeparator()
        file_menu.addAction("Settings", self._open_settings, "Ctrl+,")
        file_menu.addAction("Exit", self.close, "Ctrl+Q")

        edit_menu = menubar.addMenu("Edit")
        edit_menu.addAction("Search", lambda: self._search_bar.setFocus(), "Ctrl+F")

        view_menu = menubar.addMenu("View")
        view_menu.addAction("Toggle Theme", self._toggle_theme)

        tools_menu = menubar.addMenu("Tools")
        tools_menu.addAction("Backup Manager", self._open_backup, "Ctrl+B")
        tools_menu.addAction("Empty Trash", self._empty_trash)

    def _empty_trash(self):
        reply = QMessageBox.question(self, "Empty Trash",
            "Permanently delete all trashed notes?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            self.controller.empty_trash()

    def _show_status(self, msg: str):
        self.statusBar().showMessage(msg, 3000)

    def closeEvent(self, event):
        # Save current note before closing
        self._save_current()
        event.accept()
