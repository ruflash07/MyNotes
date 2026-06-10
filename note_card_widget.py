"""
MyNotes - Note Card Widget
Individual note card shown in the list panel.
"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                              QSizePolicy, QFrame)
from PyQt6.QtCore import Qt, pyqtSignal, QPropertyAnimation, QEasingCurve, QRect
from PyQt6.QtGui import QFont, QColor, QPainter, QBrush, QPen, QLinearGradient
from datetime import datetime
from src.models.note_model import Note


def _format_date(date_val) -> str:
    """Format a date value for display."""
    if not date_val:
        return ""
    try:
        if isinstance(date_val, str):
            dt = datetime.fromisoformat(date_val.replace("Z", "+00:00"))
        else:
            dt = date_val
        now = datetime.now()
        diff = now - dt.replace(tzinfo=None) if hasattr(dt, 'tzinfo') else now - dt
        if diff.days == 0:
            if diff.seconds < 3600:
                mins = diff.seconds // 60
                return f"{mins}m ago" if mins > 0 else "Just now"
            return f"{diff.seconds // 3600}h ago"
        elif diff.days == 1:
            return "Yesterday"
        elif diff.days < 7:
            return f"{diff.days}d ago"
        return dt.strftime("%b %d")
    except Exception:
        return str(date_val)[:10]


class NoteCardWidget(QWidget):
    """A single note card displayed in the note list."""

    clicked = pyqtSignal(int)  # emits note_id
    context_menu_requested = pyqtSignal(int, object)  # note_id, QPoint

    def __init__(self, note: Note, parent=None):
        super().__init__(parent)
        self.note = note
        self._selected = False
        self._hovered = False
        self.setObjectName("note_card")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(
            lambda pos: self.context_menu_requested.emit(self.note.id, self.mapToGlobal(pos))
        )
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(4)

        # Top row: title + icons
        top_row = QHBoxLayout()
        top_row.setSpacing(6)

        self.title_label = QLabel(self.note.title or "Untitled")
        self.title_label.setObjectName("note_card_title")
        self.title_label.setFont(QFont("Segoe UI", 13, QFont.Weight.DemiBold))
        self.title_label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        self.title_label.setMaximumWidth(220)

        top_row.addWidget(self.title_label)

        # Pin icon
        if self.note.is_pinned:
            pin_lbl = QLabel("📌")
            pin_lbl.setFont(QFont("Segoe UI", 10))
            top_row.addWidget(pin_lbl)

        # Favorite icon
        if self.note.is_favorite:
            fav_lbl = QLabel("⭐")
            fav_lbl.setFont(QFont("Segoe UI", 10))
            top_row.addWidget(fav_lbl)

        # Locked icon
        if self.note.is_locked:
            lock_lbl = QLabel("🔒")
            lock_lbl.setFont(QFont("Segoe UI", 10))
            top_row.addWidget(lock_lbl)

        layout.addLayout(top_row)

        # Preview text
        preview = self.note.content or ""
        preview = " ".join(preview.split())[:80]
        if preview:
            self.preview_label = QLabel(preview)
            self.preview_label.setObjectName("note_card_preview")
            self.preview_label.setFont(QFont("Segoe UI", 11))
            self.preview_label.setWordWrap(True)
            self.preview_label.setMaximumHeight(36)
            layout.addWidget(self.preview_label)

        # Bottom row: date + tags + word count
        bottom_row = QHBoxLayout()
        bottom_row.setSpacing(6)

        date_lbl = QLabel(_format_date(self.note.updated_at or self.note.created_at))
        date_lbl.setObjectName("note_card_date")
        date_lbl.setFont(QFont("Segoe UI", 10))
        bottom_row.addWidget(date_lbl)

        # Category chip
        if self.note.category_name:
            cat_lbl = QLabel(self.note.category_name)
            cat_lbl.setObjectName("tag_label")
            cat_lbl.setFont(QFont("Segoe UI", 10))
            bottom_row.addWidget(cat_lbl)

        bottom_row.addStretch()

        # Word count
        if self.note.word_count > 0:
            wc_lbl = QLabel(f"{self.note.word_count}w")
            wc_lbl.setObjectName("note_card_date")
            wc_lbl.setFont(QFont("Segoe UI", 10))
            bottom_row.addWidget(wc_lbl)

        layout.addLayout(bottom_row)

        # Tags row
        if self.note.tags:
            tags_row = QHBoxLayout()
            tags_row.setSpacing(4)
            for tag in self.note.tags[:3]:
                tag_lbl = QLabel(f"#{tag}")
                tag_lbl.setObjectName("tag_label")
                tag_lbl.setFont(QFont("Segoe UI", 10))
                tags_row.addWidget(tag_lbl)
            tags_row.addStretch()
            layout.addLayout(tags_row)

        self.setMinimumHeight(90)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

    def set_selected(self, selected: bool):
        self._selected = selected
        self.setProperty("selected", "true" if selected else "false")
        self.style().unpolish(self)
        self.style().polish(self)
        self.update()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self.note.id)
        super().mousePressEvent(event)

    def enterEvent(self, event):
        self._hovered = True
        self.update()
        super().enterEvent(event)

    def leaveEvent(self, event):
        self._hovered = False
        self.update()
        super().leaveEvent(event)
