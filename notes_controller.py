"""
MyNotes - Main Controller
Coordinates between models, views, and services.
"""

import logging
from typing import Optional, List
from PyQt6.QtCore import QObject, pyqtSignal, QTimer
from src.models.note_model import NoteModel, Note
from src.models.category_model import CategoryModel, TagModel
from src.models.settings_model import SettingsModel

logger = logging.getLogger(__name__)


class NotesController(QObject):
    """Main application controller."""

    note_created = pyqtSignal(object)       # Note
    note_updated = pyqtSignal(object)       # Note
    note_deleted = pyqtSignal(int)          # note_id
    notes_loaded = pyqtSignal(list)         # List[Note]
    note_selected = pyqtSignal(object)      # Note
    categories_changed = pyqtSignal()
    tags_changed = pyqtSignal()
    status_message = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.note_model = NoteModel()
        self.category_model = CategoryModel()
        self.tag_model = TagModel()
        self.settings = SettingsModel()

        self._current_note: Optional[Note] = None
        self._current_filter = "all"
        self._current_category_id = None
        self._search_query = ""

        # Auto-save timer
        self._auto_save_timer = QTimer()
        self._auto_save_timer.setSingleShot(True)
        self._auto_save_timer.timeout.connect(self._do_auto_save)

        # Auto-backup timer
        self._auto_backup_timer = QTimer()
        self._auto_backup_timer.timeout.connect(self._do_auto_backup)
        if self.settings.get_bool("auto_backup", True):
            interval_sec = self.settings.get_int("auto_backup_interval", 86400)
            self._auto_backup_timer.start(interval_sec * 1000)

    # ── Notes CRUD ────────────────────────────────────────────────────────

    def create_note(self, category_id=None) -> Note:
        """Create a new blank note."""
        note = Note(
            title="New Note",
            content="",
            category_id=category_id or self._current_category_id,
        )
        note.id = self.note_model.create(note)
        self.note_created.emit(note)
        self.status_message.emit("New note created")
        self.load_notes()
        return note

    def save_note(self, note_id: int, title: str, content: str,
                  content_html: str, word_count=0, char_count=0, reading_time=0):
        """Save (update) a note."""
        note = self.note_model.get_by_id(note_id)
        if not note:
            return
        note.title = title or "Untitled"
        note.content = content
        note.content_html = content_html
        note.word_count = word_count
        note.char_count = char_count
        note.reading_time = reading_time
        self.note_model.update(note)
        self.note_updated.emit(note)
        self.status_message.emit("Note saved ✓")
        self.load_notes()

    def schedule_auto_save(self, note_id: int, title: str, content: str,
                           content_html: str, word_count=0, char_count=0, reading_time=0):
        """Schedule an auto-save."""
        self._pending_save = (note_id, title, content, content_html,
                               word_count, char_count, reading_time)
        interval = self.settings.get_int("auto_save_interval", 30) * 1000
        self._auto_save_timer.start(interval)

    def _do_auto_save(self):
        if hasattr(self, "_pending_save") and self._pending_save:
            self.save_note(*self._pending_save)
            self._pending_save = None

    def select_note(self, note_id: int) -> Optional[Note]:
        """Select and return a note."""
        note = self.note_model.get_by_id(note_id)
        if note:
            self._current_note = note
            self.note_model.update_last_opened(note_id)
            self.note_selected.emit(note)
        return note

    def delete_note(self, note_id: int, permanent=False):
        """Delete or trash a note."""
        if permanent:
            self.note_model.delete(note_id)
            self.status_message.emit("Note permanently deleted")
        else:
            self.note_model.trash(note_id)
            self.status_message.emit("Note moved to trash")
        self.note_deleted.emit(note_id)
        self.load_notes()

    def duplicate_note(self, note_id: int) -> Optional[Note]:
        new_id = self.note_model.duplicate(note_id)
        if new_id:
            note = self.note_model.get_by_id(new_id)
            self.note_created.emit(note)
            self.load_notes()
            self.status_message.emit("Note duplicated")
            return note
        return None

    def restore_note(self, note_id: int):
        self.note_model.restore(note_id)
        self.load_notes()
        self.status_message.emit("Note restored")

    def archive_note(self, note_id: int, archived: bool):
        if archived:
            self.note_model.archive(note_id)
            self.status_message.emit("Note archived")
        else:
            self.note_model.unarchive(note_id)
            self.status_message.emit("Note unarchived")
        self.load_notes()

    def pin_note(self, note_id: int, pinned: bool):
        self.note_model.pin(note_id, pinned)
        self.load_notes()
        self.status_message.emit("Pinned" if pinned else "Unpinned")

    def favorite_note(self, note_id: int, favorited: bool):
        self.note_model.favorite(note_id, favorited)
        self.load_notes()
        self.status_message.emit("Added to favorites" if favorited else "Removed from favorites")

    # ── Loading & filtering ───────────────────────────────────────────────

    def load_notes(self):
        """Load notes based on current filter."""
        if self._search_query:
            notes = self.note_model.search(
                self._search_query,
                category_id=self._current_category_id
            )
        elif self._current_filter == "all":
            notes = self.note_model.get_all()
        elif self._current_filter == "favorites":
            notes = self.note_model.get_favorites()
        elif self._current_filter == "archived":
            notes = self.note_model.get_all(include_archived=True)
            notes = [n for n in notes if n.is_archived]
        elif self._current_filter == "trash":
            notes = self.note_model.get_all(include_trashed=True)
        elif self._current_filter == "recent":
            notes = self.note_model.get_recently_opened()
        elif self._current_filter == "category" and self._current_category_id:
            notes = self.note_model.get_by_category(self._current_category_id)
        else:
            notes = self.note_model.get_all()
        self.notes_loaded.emit(notes)

    def set_filter(self, filter_name: str, category_id=None):
        self._current_filter = filter_name
        self._current_category_id = category_id
        self._search_query = ""
        self.load_notes()

    def search(self, query: str):
        self._search_query = query
        self.load_notes()

    # ── Tags ──────────────────────────────────────────────────────────────

    def add_tag_to_note(self, note_id: int, tag_name: str):
        tag_id = self.tag_model.get_or_create(tag_name)
        self.note_model.add_tag(note_id, tag_id)
        self.tags_changed.emit()
        self.load_notes()

    def remove_tag_from_note(self, note_id: int, tag_name: str):
        tag = next((t for t in self.tag_model.get_all() if t.name == tag_name), None)
        if tag:
            self.note_model.remove_tag(note_id, tag.id)
        self.load_notes()

    # ── Categories ────────────────────────────────────────────────────────

    def create_category(self, name: str, color: str = "#6C63FF", icon: str = "folder"):
        from src.models.category_model import Category
        cat = Category(name=name, color=color, icon=icon)
        cat.id = self.category_model.create(cat)
        self.categories_changed.emit()
        return cat

    def delete_category(self, category_id: int):
        self.category_model.delete(category_id)
        self.categories_changed.emit()
        self.load_notes()

    # ── Stats ─────────────────────────────────────────────────────────────

    def get_stats(self) -> dict:
        return self.note_model.get_stats()

    def get_note_versions(self, note_id: int) -> list:
        return self.note_model.get_versions(note_id)

    def empty_trash(self):
        self.note_model.empty_trash()
        self.load_notes()
        self.status_message.emit("Trash emptied")

    # ── Auto backup ───────────────────────────────────────────────────────

    def _do_auto_backup(self):
        if self.settings.get_bool("auto_backup", True):
            try:
                from src.services.backup_service import BackupService
                BackupService().create_backup(is_auto=True)
                logger.info("Auto backup completed")
            except Exception as e:
                logger.error(f"Auto backup failed: {e}")
