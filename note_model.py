"""
MyNotes - Note Model
Represents the Note data model and handles note-related DB operations.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, List
from src.database.db_manager import DatabaseManager


@dataclass
class Note:
    id: Optional[int] = None
    title: str = "Untitled Note"
    content: str = ""
    content_html: str = ""
    category_id: Optional[int] = None
    is_pinned: bool = False
    is_archived: bool = False
    is_trashed: bool = False
    is_favorite: bool = False
    is_locked: bool = False
    color: str = "#FFFFFF"
    word_count: int = 0
    char_count: int = 0
    reading_time: int = 0
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    trashed_at: Optional[datetime] = None
    last_opened: Optional[datetime] = None
    reminder_at: Optional[datetime] = None
    version: int = 1
    tags: List[str] = field(default_factory=list)
    category_name: str = ""
    category_color: str = ""

    @classmethod
    def from_dict(cls, data: dict) -> "Note":
        note = cls()
        for key, value in data.items():
            if hasattr(note, key):
                if key in ("is_pinned", "is_archived", "is_trashed", "is_favorite", "is_locked"):
                    setattr(note, key, bool(value))
                else:
                    setattr(note, key, value)
        return note

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "content": self.content,
            "content_html": self.content_html,
            "category_id": self.category_id,
            "is_pinned": int(self.is_pinned),
            "is_archived": int(self.is_archived),
            "is_trashed": int(self.is_trashed),
            "is_favorite": int(self.is_favorite),
            "is_locked": int(self.is_locked),
            "color": self.color,
            "word_count": self.word_count,
            "char_count": self.char_count,
            "reading_time": self.reading_time,
            "reminder_at": str(self.reminder_at) if self.reminder_at else None,
        }


class NoteModel:
    """Database operations for Notes."""

    def __init__(self):
        self.db = DatabaseManager()

    def create(self, note: Note) -> int:
        """Create a new note and return its ID."""
        cursor = self.db.execute(
            """INSERT INTO notes (title, content, content_html, category_id,
               is_pinned, is_favorite, color, word_count, char_count, reading_time)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                note.title, note.content, note.content_html, note.category_id,
                int(note.is_pinned), int(note.is_favorite), note.color,
                note.word_count, note.char_count, note.reading_time,
            ),
        )
        return cursor.lastrowid

    def update(self, note: Note):
        """Update an existing note."""
        # Save version history first
        existing = self.get_by_id(note.id)
        if existing:
            self.db.execute(
                """INSERT INTO note_versions (note_id, title, content, content_html, version)
                   VALUES (?, ?, ?, ?, ?)""",
                (note.id, existing.title, existing.content, existing.content_html, existing.version),
            )

        self.db.execute(
            """UPDATE notes SET title=?, content=?, content_html=?, category_id=?,
               is_pinned=?, is_archived=?, is_favorite=?, is_locked=?, color=?,
               word_count=?, char_count=?, reading_time=?, reminder_at=?,
               version=version+1 WHERE id=?""",
            (
                note.title, note.content, note.content_html, note.category_id,
                int(note.is_pinned), int(note.is_archived), int(note.is_favorite),
                int(note.is_locked), note.color, note.word_count, note.char_count,
                note.reading_time, str(note.reminder_at) if note.reminder_at else None,
                note.id,
            ),
        )

    def delete(self, note_id: int):
        """Permanently delete a note."""
        self.db.execute("DELETE FROM notes WHERE id=?", (note_id,))

    def trash(self, note_id: int):
        """Move note to trash."""
        self.db.execute(
            "UPDATE notes SET is_trashed=1, trashed_at=CURRENT_TIMESTAMP WHERE id=?",
            (note_id,),
        )

    def restore(self, note_id: int):
        """Restore note from trash."""
        self.db.execute(
            "UPDATE notes SET is_trashed=0, trashed_at=NULL WHERE id=?",
            (note_id,),
        )

    def archive(self, note_id: int):
        self.db.execute("UPDATE notes SET is_archived=1 WHERE id=?", (note_id,))

    def unarchive(self, note_id: int):
        self.db.execute("UPDATE notes SET is_archived=0 WHERE id=?", (note_id,))

    def pin(self, note_id: int, pinned: bool):
        self.db.execute("UPDATE notes SET is_pinned=? WHERE id=?", (int(pinned), note_id))

    def favorite(self, note_id: int, fav: bool):
        self.db.execute("UPDATE notes SET is_favorite=? WHERE id=?", (int(fav), note_id))

    def get_by_id(self, note_id: int) -> Optional[Note]:
        row = self.db.fetchone(
            """SELECT n.*, c.name as category_name, c.color as category_color
               FROM notes n LEFT JOIN categories c ON n.category_id=c.id
               WHERE n.id=?""",
            (note_id,),
        )
        if row:
            note = Note.from_dict(row)
            note.tags = self._get_tags(note_id)
            return note
        return None

    def get_all(self, include_archived=False, include_trashed=False) -> List[Note]:
        """Get all active notes."""
        conditions = ["n.is_trashed=0"]
        if not include_archived:
            conditions.append("n.is_archived=0")
        if include_trashed:
            conditions = ["n.is_trashed=1"]

        where = " AND ".join(conditions)
        rows = self.db.fetchall(
            f"""SELECT n.*, c.name as category_name, c.color as category_color
                FROM notes n LEFT JOIN categories c ON n.category_id=c.id
                WHERE {where}
                ORDER BY n.is_pinned DESC, n.updated_at DESC"""
        )
        notes = []
        for row in rows:
            note = Note.from_dict(row)
            note.tags = self._get_tags(note.id)
            notes.append(note)
        return notes

    def get_by_category(self, category_id: int) -> List[Note]:
        rows = self.db.fetchall(
            """SELECT n.*, c.name as category_name, c.color as category_color
               FROM notes n LEFT JOIN categories c ON n.category_id=c.id
               WHERE n.category_id=? AND n.is_trashed=0 AND n.is_archived=0
               ORDER BY n.is_pinned DESC, n.updated_at DESC""",
            (category_id,),
        )
        notes = []
        for row in rows:
            note = Note.from_dict(row)
            note.tags = self._get_tags(note.id)
            notes.append(note)
        return notes

    def search(self, query: str, category_id=None, tag=None,
               date_from=None, date_to=None) -> List[Note]:
        """Advanced search across notes."""
        conditions = ["n.is_trashed=0"]
        params = []

        if query:
            conditions.append("(n.title LIKE ? OR n.content LIKE ?)")
            q = f"%{query}%"
            params.extend([q, q])
        if category_id:
            conditions.append("n.category_id=?")
            params.append(category_id)
        if date_from:
            conditions.append("n.created_at >= ?")
            params.append(date_from)
        if date_to:
            conditions.append("n.created_at <= ?")
            params.append(date_to)

        where = " AND ".join(conditions)
        rows = self.db.fetchall(
            f"""SELECT DISTINCT n.*, c.name as category_name, c.color as category_color
                FROM notes n
                LEFT JOIN categories c ON n.category_id=c.id
                LEFT JOIN note_tags nt ON n.id=nt.note_id
                LEFT JOIN tags t ON nt.tag_id=t.id
                WHERE {where}
                ORDER BY n.updated_at DESC""",
            params,
        )
        notes = []
        for row in rows:
            note = Note.from_dict(row)
            note.tags = self._get_tags(note.id)
            if tag and tag not in note.tags:
                continue
            notes.append(note)
        return notes

    def duplicate(self, note_id: int) -> int:
        """Duplicate a note and return the new note's ID."""
        note = self.get_by_id(note_id)
        if not note:
            return None
        note.id = None
        note.title = f"{note.title} (Copy)"
        note.is_pinned = False
        new_id = self.create(note)
        # Copy tags
        for tag in note.tags:
            self._add_tag_by_name(new_id, tag)
        return new_id

    def update_last_opened(self, note_id: int):
        self.db.execute(
            "UPDATE notes SET last_opened=CURRENT_TIMESTAMP WHERE id=?",
            (note_id,),
        )

    def get_recently_opened(self, limit=10) -> List[Note]:
        rows = self.db.fetchall(
            """SELECT n.*, c.name as category_name, c.color as category_color
               FROM notes n LEFT JOIN categories c ON n.category_id=c.id
               WHERE n.is_trashed=0 AND n.last_opened IS NOT NULL
               ORDER BY n.last_opened DESC LIMIT ?""",
            (limit,),
        )
        return [Note.from_dict(row) for row in rows]

    def get_favorites(self) -> List[Note]:
        rows = self.db.fetchall(
            """SELECT n.*, c.name as category_name, c.color as category_color
               FROM notes n LEFT JOIN categories c ON n.category_id=c.id
               WHERE n.is_favorite=1 AND n.is_trashed=0
               ORDER BY n.updated_at DESC"""
        )
        return [Note.from_dict(row) for row in rows]

    def get_versions(self, note_id: int) -> list:
        return self.db.fetchall(
            "SELECT * FROM note_versions WHERE note_id=? ORDER BY saved_at DESC",
            (note_id,),
        )

    def get_stats(self) -> dict:
        total = self.db.fetchone("SELECT COUNT(*) as c FROM notes WHERE is_trashed=0")
        pinned = self.db.fetchone("SELECT COUNT(*) as c FROM notes WHERE is_pinned=1 AND is_trashed=0")
        archived = self.db.fetchone("SELECT COUNT(*) as c FROM notes WHERE is_archived=1")
        trashed = self.db.fetchone("SELECT COUNT(*) as c FROM notes WHERE is_trashed=1")
        favorites = self.db.fetchone("SELECT COUNT(*) as c FROM notes WHERE is_favorite=1 AND is_trashed=0")
        words = self.db.fetchone("SELECT SUM(word_count) as c FROM notes WHERE is_trashed=0")
        return {
            "total": total["c"] if total else 0,
            "pinned": pinned["c"] if pinned else 0,
            "archived": archived["c"] if archived else 0,
            "trashed": trashed["c"] if trashed else 0,
            "favorites": favorites["c"] if favorites else 0,
            "total_words": words["c"] if words and words["c"] else 0,
        }

    def add_tag(self, note_id: int, tag_id: int):
        self.db.execute(
            "INSERT OR IGNORE INTO note_tags (note_id, tag_id) VALUES (?, ?)",
            (note_id, tag_id),
        )

    def remove_tag(self, note_id: int, tag_id: int):
        self.db.execute(
            "DELETE FROM note_tags WHERE note_id=? AND tag_id=?",
            (note_id, tag_id),
        )

    def _get_tags(self, note_id: int) -> List[str]:
        rows = self.db.fetchall(
            """SELECT t.name FROM tags t
               JOIN note_tags nt ON t.id=nt.tag_id
               WHERE nt.note_id=?""",
            (note_id,),
        )
        return [row["name"] for row in rows]

    def _add_tag_by_name(self, note_id: int, tag_name: str):
        tag = self.db.fetchone("SELECT id FROM tags WHERE name=?", (tag_name,))
        if tag:
            self.add_tag(note_id, tag["id"])

    def empty_trash(self):
        self.db.execute("DELETE FROM notes WHERE is_trashed=1")
