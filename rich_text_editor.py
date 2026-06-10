"""
MyNotes - Rich Text Editor
Full-featured rich text editor with formatting toolbar.
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QToolBar, QTextEdit,
    QLineEdit, QLabel, QPushButton, QComboBox, QColorDialog,
    QFontComboBox, QSpinBox, QFrame, QSizePolicy, QMenu, QWidgetAction,
    QInputDialog,
)
from PyQt6.QtCore import Qt, pyqtSignal, QTimer, QSize
from PyQt6.QtGui import (
    QFont, QTextCharFormat, QTextCursor, QColor, QTextListFormat,
    QTextBlockFormat, QAction, QKeySequence, QTextTable, QTextTableFormat,
    QTextFrameFormat,
)


class RichTextEditor(QWidget):
    """Rich text editor with a full formatting toolbar."""

    content_changed = pyqtSignal()
    title_changed = pyqtSignal(str)
    word_count_changed = pyqtSignal(int, int, int)  # words, chars, reading_time

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("editor_panel")
        self._note_id = None
        self._auto_save_timer = QTimer()
        self._auto_save_timer.setSingleShot(True)
        self._auto_save_timer.timeout.connect(self.content_changed.emit)
        self._build_ui()
        self._connect_signals()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Title field
        self.title_edit = QLineEdit()
        self.title_edit.setObjectName("note_title_edit")
        self.title_edit.setPlaceholderText("Note title...")
        self.title_edit.setFont(QFont("Segoe UI", 24, QFont.Weight.Bold))
        layout.addWidget(self.title_edit)

        # Toolbar
        toolbar = self._build_toolbar()
        layout.addWidget(toolbar)

        # Editor
        self.editor = QTextEdit()
        self.editor.setObjectName("main_editor")
        self.editor.setPlaceholderText("Start writing your note...\n\nUse the toolbar above to format your text.")
        self.editor.setFont(QFont("Segoe UI", 14))
        layout.addWidget(self.editor)

        # Status bar
        status = QFrame()
        status.setObjectName("status_bar")
        status.setFixedHeight(28)
        status_layout = QHBoxLayout(status)
        status_layout.setContentsMargins(16, 0, 16, 0)

        self.word_count_label = QLabel("0 words")
        self.char_count_label = QLabel("0 chars")
        self.reading_time_label = QLabel("< 1 min read")
        for lbl in (self.word_count_label, self.char_count_label, self.reading_time_label):
            lbl.setFont(QFont("Segoe UI", 10))
            lbl.setObjectName("note_card_date")

        status_layout.addWidget(self.word_count_label)
        status_layout.addWidget(QLabel("·"))
        status_layout.addWidget(self.char_count_label)
        status_layout.addWidget(QLabel("·"))
        status_layout.addWidget(self.reading_time_label)
        status_layout.addStretch()

        self.autosave_label = QLabel("All changes saved")
        self.autosave_label.setFont(QFont("Segoe UI", 10))
        self.autosave_label.setObjectName("note_card_date")
        status_layout.addWidget(self.autosave_label)

        layout.addWidget(status)

    def _build_toolbar(self) -> QWidget:
        toolbar = QFrame()
        toolbar.setObjectName("editor_toolbar")
        toolbar.setFixedHeight(44)
        layout = QHBoxLayout(toolbar)
        layout.setContentsMargins(8, 4, 8, 4)
        layout.setSpacing(2)

        def make_btn(icon_text, tooltip, checkable=False, callback=None):
            btn = QPushButton(icon_text)
            btn.setObjectName("toolbar_btn")
            btn.setToolTip(tooltip)
            btn.setCheckable(checkable)
            btn.setFixedSize(QSize(30, 30))
            btn.setFont(QFont("Segoe UI", 12))
            if callback:
                btn.clicked.connect(callback)
            return btn

        def sep():
            f = QFrame()
            f.setFrameShape(QFrame.Shape.VLine)
            f.setObjectName("toolbar_separator")
            f.setFixedHeight(24)
            return f

        # Font family
        self.font_combo = QFontComboBox()
        self.font_combo.setFixedWidth(130)
        self.font_combo.setFixedHeight(28)
        self.font_combo.currentFontChanged.connect(self._set_font_family)
        layout.addWidget(self.font_combo)

        # Font size
        self.size_spin = QSpinBox()
        self.size_spin.setRange(6, 96)
        self.size_spin.setValue(14)
        self.size_spin.setFixedSize(55, 28)
        self.size_spin.valueChanged.connect(self._set_font_size)
        layout.addWidget(self.size_spin)

        layout.addWidget(sep())

        # Bold / Italic / Underline
        self.bold_btn = make_btn("B", "Bold (Ctrl+B)", checkable=True, callback=self._toggle_bold)
        self.bold_btn.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        self.italic_btn = make_btn("I", "Italic (Ctrl+I)", checkable=True, callback=self._toggle_italic)
        self.italic_btn.setFont(QFont("Segoe UI", 12, QFont.Weight.StyleItalic.value))
        self.underline_btn = make_btn("U̲", "Underline (Ctrl+U)", checkable=True, callback=self._toggle_underline)
        self.strike_btn = make_btn("S̶", "Strikethrough", checkable=True, callback=self._toggle_strikethrough)
        self.highlight_btn = make_btn("H", "Highlight", callback=self._toggle_highlight)

        for btn in (self.bold_btn, self.italic_btn, self.underline_btn, self.strike_btn, self.highlight_btn):
            layout.addWidget(btn)

        layout.addWidget(sep())

        # Colors
        self.text_color_btn = make_btn("A", "Text Color", callback=self._pick_text_color)
        self.text_color_btn.setStyleSheet("color: #FF6584;")
        layout.addWidget(self.text_color_btn)

        layout.addWidget(sep())

        # Alignment
        self.align_left_btn = make_btn("≡", "Align Left", checkable=True,
                                        callback=lambda: self._set_alignment(Qt.AlignmentFlag.AlignLeft))
        self.align_center_btn = make_btn("☰", "Center", checkable=True,
                                          callback=lambda: self._set_alignment(Qt.AlignmentFlag.AlignCenter))
        self.align_right_btn = make_btn("≡", "Align Right", checkable=True,
                                         callback=lambda: self._set_alignment(Qt.AlignmentFlag.AlignRight))
        layout.addWidget(self.align_left_btn)
        layout.addWidget(self.align_center_btn)
        layout.addWidget(self.align_right_btn)

        layout.addWidget(sep())

        # Lists
        ul_btn = make_btn("•≡", "Bullet List", callback=self._insert_bullet_list)
        ol_btn = make_btn("1≡", "Numbered List", callback=self._insert_numbered_list)
        layout.addWidget(ul_btn)
        layout.addWidget(ol_btn)

        layout.addWidget(sep())

        # Extra
        link_btn = make_btn("🔗", "Insert Link", callback=self._insert_link)
        table_btn = make_btn("⊞", "Insert Table", callback=self._insert_table)
        hr_btn = make_btn("—", "Insert Divider", callback=self._insert_hr)
        layout.addWidget(link_btn)
        layout.addWidget(table_btn)
        layout.addWidget(hr_btn)

        layout.addStretch()

        # Clear formatting
        clear_btn = make_btn("✕", "Clear Formatting", callback=self._clear_formatting)
        layout.addWidget(clear_btn)

        return toolbar

    def _connect_signals(self):
        self.editor.textChanged.connect(self._on_content_changed)
        self.editor.cursorPositionChanged.connect(self._update_toolbar_state)
        self.title_edit.textChanged.connect(self.title_changed.emit)

        # Keyboard shortcuts
        QAction("Bold", self, shortcut=QKeySequence.StandardKey.Bold,
                triggered=self._toggle_bold).setParent(self.editor)
        QAction("Italic", self, shortcut=QKeySequence.StandardKey.Italic,
                triggered=self._toggle_italic).setParent(self.editor)
        QAction("Underline", self, shortcut=QKeySequence.StandardKey.Underline,
                triggered=self._toggle_underline).setParent(self.editor)

    def _on_content_changed(self):
        text = self.editor.toPlainText()
        words = len(text.split()) if text.strip() else 0
        chars = len(text)
        reading_time = max(1, words // 200)

        self.word_count_label.setText(f"{words:,} words")
        self.char_count_label.setText(f"{chars:,} chars")
        self.reading_time_label.setText(f"{reading_time} min read")
        self.word_count_changed.emit(words, chars, reading_time)

        self.autosave_label.setText("Saving...")
        self._auto_save_timer.start(1500)

    def on_saved(self):
        self.autosave_label.setText("All changes saved ✓")

    # ── Formatting methods ────────────────────────────────────────────────

    def _toggle_bold(self):
        fmt = QTextCharFormat()
        cursor = self.editor.textCursor()
        current = cursor.charFormat().fontWeight()
        fmt.setFontWeight(QFont.Weight.Normal if current == QFont.Weight.Bold else QFont.Weight.Bold)
        cursor.mergeCharFormat(fmt)

    def _toggle_italic(self):
        fmt = QTextCharFormat()
        cursor = self.editor.textCursor()
        fmt.setFontItalic(not cursor.charFormat().fontItalic())
        cursor.mergeCharFormat(fmt)

    def _toggle_underline(self):
        fmt = QTextCharFormat()
        cursor = self.editor.textCursor()
        fmt.setFontUnderline(not cursor.charFormat().fontUnderline())
        cursor.mergeCharFormat(fmt)

    def _toggle_strikethrough(self):
        fmt = QTextCharFormat()
        cursor = self.editor.textCursor()
        fmt.setFontStrikeOut(not cursor.charFormat().fontStrikeOut())
        cursor.mergeCharFormat(fmt)

    def _toggle_highlight(self):
        fmt = QTextCharFormat()
        cursor = self.editor.textCursor()
        current_bg = cursor.charFormat().background().color()
        if current_bg == QColor("#FFD700"):
            fmt.setBackground(QColor("transparent"))
        else:
            fmt.setBackground(QColor("#FFD700"))
            fmt.setForeground(QColor("#000000"))
        cursor.mergeCharFormat(fmt)

    def _pick_text_color(self):
        color = QColorDialog.getColor(parent=self)
        if color.isValid():
            fmt = QTextCharFormat()
            fmt.setForeground(color)
            self.editor.textCursor().mergeCharFormat(fmt)

    def _set_font_family(self, font):
        fmt = QTextCharFormat()
        fmt.setFontFamilies([font.family()])
        self.editor.textCursor().mergeCharFormat(fmt)

    def _set_font_size(self, size):
        fmt = QTextCharFormat()
        fmt.setFontPointSize(size)
        self.editor.textCursor().mergeCharFormat(fmt)

    def _set_alignment(self, alignment):
        self.editor.setAlignment(alignment)

    def _insert_bullet_list(self):
        cursor = self.editor.textCursor()
        list_fmt = QTextListFormat()
        list_fmt.setStyle(QTextListFormat.Style.ListDisc)
        list_fmt.setIndent(1)
        cursor.createList(list_fmt)

    def _insert_numbered_list(self):
        cursor = self.editor.textCursor()
        list_fmt = QTextListFormat()
        list_fmt.setStyle(QTextListFormat.Style.ListDecimal)
        list_fmt.setIndent(1)
        cursor.createList(list_fmt)

    def _insert_link(self):
        url, ok = QInputDialog.getText(self, "Insert Link", "Enter URL:")
        if ok and url:
            text, ok2 = QInputDialog.getText(self, "Link Text", "Enter display text:", text=url)
            if ok2:
                cursor = self.editor.textCursor()
                fmt = QTextCharFormat()
                fmt.setAnchor(True)
                fmt.setAnchorHref(url)
                fmt.setForeground(QColor("#6C63FF"))
                fmt.setFontUnderline(True)
                cursor.insertText(text or url, fmt)

    def _insert_table(self):
        rows, ok1 = QInputDialog.getInt(self, "Insert Table", "Number of rows:", 3, 1, 20)
        if not ok1:
            return
        cols, ok2 = QInputDialog.getInt(self, "Insert Table", "Number of columns:", 3, 1, 10)
        if not ok2:
            return
        cursor = self.editor.textCursor()
        fmt = QTextTableFormat()
        fmt.setCellPadding(6)
        fmt.setCellSpacing(1)
        fmt.setBorder(1)
        fmt.setBorderCollapse(True)
        cursor.insertTable(rows, cols, fmt)

    def _insert_hr(self):
        cursor = self.editor.textCursor()
        cursor.insertHtml("<hr style='border: 1px solid #2A2A45;'>")

    def _clear_formatting(self):
        fmt = QTextCharFormat()
        self.editor.textCursor().setCharFormat(fmt)

    def _update_toolbar_state(self):
        cursor = self.editor.textCursor()
        fmt = cursor.charFormat()
        self.bold_btn.setChecked(fmt.fontWeight() == QFont.Weight.Bold)
        self.italic_btn.setChecked(fmt.fontItalic())
        self.underline_btn.setChecked(fmt.fontUnderline())
        self.strike_btn.setChecked(fmt.fontStrikeOut())

    # ── Public API ────────────────────────────────────────────────────────

    def load_note(self, note):
        """Load a note into the editor."""
        self._note_id = note.id
        self.title_edit.blockSignals(True)
        self.title_edit.setText(note.title or "")
        self.title_edit.blockSignals(False)
        self.editor.blockSignals(True)
        if note.content_html:
            self.editor.setHtml(note.content_html)
        else:
            self.editor.setPlainText(note.content or "")
        self.editor.blockSignals(False)
        self._on_content_changed()

    def get_title(self) -> str:
        return self.title_edit.text()

    def get_plain_text(self) -> str:
        return self.editor.toPlainText()

    def get_html(self) -> str:
        return self.editor.toHtml()

    def get_markdown(self) -> str:
        """Basic HTML to Markdown conversion."""
        html = self.editor.toHtml()
        try:
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(html, "html.parser")
            text = soup.get_text()
            return text
        except ImportError:
            return self.editor.toPlainText()

    def get_stats(self) -> tuple:
        text = self.editor.toPlainText()
        words = len(text.split()) if text.strip() else 0
        chars = len(text)
        reading_time = max(1, words // 200)
        return words, chars, reading_time

    def clear(self):
        self.title_edit.clear()
        self.editor.clear()

    def set_enabled(self, enabled: bool):
        self.title_edit.setEnabled(enabled)
        self.editor.setEnabled(enabled)
