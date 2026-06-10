"""
MyNotes - Category and Tag Models
"""

from dataclasses import dataclass
from typing import Optional, List
from src.database.db_manager import DatabaseManager


@dataclass
class Category:
    id: Optional[int] = None
    name: str = ""
    color: str = "#6C63FF"
    icon: str = "folder"
    parent_id: Optional[int] = None
    sort_order: int = 0
    note_count: int = 0

    @classmethod
    def from_dict(cls, data: dict) -> "Category":
        cat = cls()
        for k, v in data.items():
            if hasattr(cat, k):
                setattr(cat, k, v)
        return cat


@dataclass
class Tag:
    id: Optional[int] = None
    name: str = ""
    color: str = "#FF6584"
    note_count: int = 0

    @classmethod
    def from_dict(cls, data: dict) -> "Tag":
        tag = cls()
        for k, v in data.items():
            if hasattr(tag, k):
                setattr(tag, k, v)
        return tag


class CategoryModel:
    def __init__(self):
        self.db = DatabaseManager()

    def create(self, category: Category) -> int:
        cursor = self.db.execute(
            "INSERT INTO categories (name, color, icon, parent_id) VALUES (?, ?, ?, ?)",
            (category.name, category.color, category.icon, category.parent_id),
        )
        return cursor.lastrowid

    def update(self, category: Category):
        self.db.execute(
            "UPDATE categories SET name=?, color=?, icon=? WHERE id=?",
            (category.name, category.color, category.icon, category.id),
        )

    def delete(self, category_id: int):
        self.db.execute("DELETE FROM categories WHERE id=?", (category_id,))

    def get_all(self) -> List[Category]:
        rows = self.db.fetchall(
            """SELECT c.*, COUNT(n.id) as note_count
               FROM categories c
               LEFT JOIN notes n ON c.id=n.category_id AND n.is_trashed=0 AND n.is_archived=0
               GROUP BY c.id ORDER BY c.sort_order, c.name"""
        )
        return [Category.from_dict(row) for row in rows]

    def get_by_id(self, cat_id: int) -> Optional[Category]:
        row = self.db.fetchone("SELECT * FROM categories WHERE id=?", (cat_id,))
        return Category.from_dict(row) if row else None


class TagModel:
    def __init__(self):
        self.db = DatabaseManager()

    def create(self, tag: Tag) -> int:
        cursor = self.db.execute(
            "INSERT OR IGNORE INTO tags (name, color) VALUES (?, ?)",
            (tag.name, tag.color),
        )
        if cursor.lastrowid == 0:
            row = self.db.fetchone("SELECT id FROM tags WHERE name=?", (tag.name,))
            return row["id"] if row else None
        return cursor.lastrowid

    def get_all(self) -> List[Tag]:
        rows = self.db.fetchall(
            """SELECT t.*, COUNT(nt.note_id) as note_count
               FROM tags t
               LEFT JOIN note_tags nt ON t.id=nt.tag_id
               GROUP BY t.id ORDER BY t.name"""
        )
        return [Tag.from_dict(row) for row in rows]

    def delete(self, tag_id: int):
        self.db.execute("DELETE FROM tags WHERE id=?", (tag_id,))

    def get_or_create(self, name: str) -> int:
        row = self.db.fetchone("SELECT id FROM tags WHERE name=?", (name,))
        if row:
            return row["id"]
        tag = Tag(name=name)
        return self.create(tag)
