"""
MyNotes - Theme System
Dark and Light mode stylesheets with glassmorphism effects.
"""


DARK_THEME = """
/* ===== GLOBAL ===== */
QWidget {
    background-color: #0F0F1A;
    color: #E8E8F0;
    font-family: 'Segoe UI', 'SF Pro Display', Arial, sans-serif;
    font-size: 13px;
    selection-background-color: #6C63FF;
    selection-color: #FFFFFF;
}

/* ===== MAIN WINDOW ===== */
QMainWindow {
    background-color: #0F0F1A;
}

/* ===== SIDEBAR ===== */
#sidebar {
    background-color: #13131F;
    border-right: 1px solid #1E1E30;
    min-width: 220px;
    max-width: 280px;
}

#sidebar_header {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
        stop:0 #6C63FF, stop:1 #A78BFA);
    padding: 20px 16px;
    border-radius: 0px;
}

#app_title {
    color: #FFFFFF;
    font-size: 20px;
    font-weight: 700;
    letter-spacing: 1px;
}

#app_subtitle {
    color: rgba(255,255,255,0.7);
    font-size: 11px;
}

/* ===== SIDEBAR BUTTONS ===== */
#nav_button {
    background-color: transparent;
    border: none;
    border-radius: 10px;
    padding: 10px 14px;
    text-align: left;
    color: #9898B8;
    font-size: 13px;
    margin: 2px 8px;
}

#nav_button:hover {
    background-color: rgba(108, 99, 255, 0.12);
    color: #C4C4E0;
}

#nav_button[active="true"] {
    background-color: rgba(108, 99, 255, 0.2);
    color: #A78BFA;
    font-weight: 600;
    border-left: 3px solid #6C63FF;
}

/* ===== NOTE LIST PANEL ===== */
#note_list_panel {
    background-color: #111120;
    border-right: 1px solid #1E1E30;
    min-width: 260px;
    max-width: 340px;
}

#panel_header {
    background-color: #111120;
    padding: 16px;
    border-bottom: 1px solid #1E1E30;
}

#panel_title {
    color: #E8E8F0;
    font-size: 18px;
    font-weight: 700;
}

/* ===== NOTE CARDS ===== */
#note_card {
    background-color: #16162A;
    border: 1px solid #1E1E35;
    border-radius: 12px;
    padding: 12px 14px;
    margin: 4px 8px;
}

#note_card:hover {
    background-color: #1C1C35;
    border-color: #6C63FF;
}

#note_card[selected="true"] {
    background-color: rgba(108, 99, 255, 0.15);
    border-color: #6C63FF;
}

#note_card_title {
    color: #E8E8F0;
    font-size: 14px;
    font-weight: 600;
}

#note_card_preview {
    color: #6868A0;
    font-size: 12px;
}

#note_card_date {
    color: #4A4A78;
    font-size: 11px;
}

/* ===== EDITOR AREA ===== */
#editor_panel {
    background-color: #0F0F1A;
}

#editor_toolbar {
    background-color: #13131F;
    border-bottom: 1px solid #1E1E30;
    padding: 6px 12px;
    spacing: 4px;
}

#toolbar_btn {
    background-color: transparent;
    border: none;
    border-radius: 6px;
    padding: 5px 8px;
    color: #8888B0;
    font-size: 13px;
    min-width: 28px;
    min-height: 28px;
}

#toolbar_btn:hover {
    background-color: rgba(108, 99, 255, 0.15);
    color: #A78BFA;
}

#toolbar_btn:checked {
    background-color: rgba(108, 99, 255, 0.25);
    color: #6C63FF;
}

#toolbar_separator {
    background-color: #1E1E30;
    max-width: 1px;
    margin: 4px 4px;
}

/* ===== TEXT EDITOR ===== */
QTextEdit#main_editor {
    background-color: #0F0F1A;
    border: none;
    color: #E8E8F0;
    font-size: 15px;
    line-height: 1.8;
    padding: 24px 40px;
    selection-background-color: rgba(108, 99, 255, 0.4);
}

#note_title_edit {
    background-color: transparent;
    border: none;
    border-bottom: 2px solid #1E1E35;
    color: #FFFFFF;
    font-size: 26px;
    font-weight: 700;
    padding: 16px 40px 12px 40px;
}

#note_title_edit:focus {
    border-bottom-color: #6C63FF;
}

/* ===== SEARCH BAR ===== */
#search_bar {
    background-color: #1A1A2E;
    border: 1px solid #2A2A45;
    border-radius: 10px;
    padding: 8px 14px 8px 36px;
    color: #C4C4E0;
    font-size: 13px;
}

#search_bar:focus {
    border-color: #6C63FF;
    background-color: #1E1E35;
}

/* ===== BUTTONS ===== */
QPushButton#primary_btn {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #6C63FF, stop:1 #A78BFA);
    color: white;
    border: none;
    border-radius: 10px;
    padding: 10px 22px;
    font-size: 13px;
    font-weight: 600;
}

QPushButton#primary_btn:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #7C73FF, stop:1 #B79BFF);
}

QPushButton#primary_btn:pressed {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #5C53EF, stop:1 #9770F0);
}

QPushButton#danger_btn {
    background-color: transparent;
    color: #FF6584;
    border: 1px solid #FF6584;
    border-radius: 10px;
    padding: 8px 18px;
    font-size: 13px;
}

QPushButton#danger_btn:hover {
    background-color: rgba(255, 101, 132, 0.12);
}

QPushButton#icon_btn {
    background-color: transparent;
    border: none;
    border-radius: 8px;
    padding: 6px;
    color: #6868A0;
}

QPushButton#icon_btn:hover {
    background-color: rgba(108, 99, 255, 0.12);
    color: #A78BFA;
}

/* ===== SCROLLBAR ===== */
QScrollBar:vertical {
    background: transparent;
    width: 6px;
    margin: 0;
}

QScrollBar::handle:vertical {
    background: #2A2A45;
    border-radius: 3px;
    min-height: 30px;
}

QScrollBar::handle:vertical:hover {
    background: #6C63FF;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}

QScrollBar:horizontal {
    background: transparent;
    height: 6px;
}

QScrollBar::handle:horizontal {
    background: #2A2A45;
    border-radius: 3px;
}

/* ===== STATUS BAR ===== */
#status_bar {
    background-color: #13131F;
    border-top: 1px solid #1E1E30;
    padding: 4px 16px;
    color: #4A4A78;
    font-size: 11px;
}

/* ===== DIALOGS ===== */
QDialog {
    background-color: #13131F;
    border-radius: 16px;
}

QDialog QLabel {
    color: #C4C4E0;
}

/* ===== COMBO BOX ===== */
QComboBox {
    background-color: #1A1A2E;
    border: 1px solid #2A2A45;
    border-radius: 8px;
    padding: 6px 12px;
    color: #C4C4E0;
    min-width: 80px;
}

QComboBox:hover {
    border-color: #6C63FF;
}

QComboBox QAbstractItemView {
    background-color: #1A1A2E;
    border: 1px solid #2A2A45;
    selection-background-color: #6C63FF;
    color: #C4C4E0;
}

QComboBox::drop-down {
    border: none;
    padding-right: 8px;
}

/* ===== SPIN BOX ===== */
QSpinBox {
    background-color: #1A1A2E;
    border: 1px solid #2A2A45;
    border-radius: 8px;
    padding: 6px;
    color: #C4C4E0;
}

/* ===== LINE EDIT ===== */
QLineEdit {
    background-color: #1A1A2E;
    border: 1px solid #2A2A45;
    border-radius: 8px;
    padding: 8px 12px;
    color: #C4C4E0;
}

QLineEdit:focus {
    border-color: #6C63FF;
}

/* ===== LIST WIDGET ===== */
QListWidget {
    background-color: transparent;
    border: none;
}

QListWidget::item {
    border-radius: 8px;
    padding: 4px;
}

QListWidget::item:selected {
    background-color: rgba(108, 99, 255, 0.2);
}

/* ===== TAB WIDGET ===== */
QTabWidget::pane {
    border: 1px solid #1E1E30;
    border-radius: 8px;
}

QTabBar::tab {
    background-color: transparent;
    color: #6868A0;
    padding: 8px 16px;
    border-radius: 6px;
    margin: 2px;
}

QTabBar::tab:selected {
    background-color: rgba(108, 99, 255, 0.2);
    color: #A78BFA;
}

/* ===== MENU ===== */
QMenu {
    background-color: #1A1A2E;
    border: 1px solid #2A2A45;
    border-radius: 10px;
    padding: 6px;
}

QMenu::item {
    padding: 8px 20px;
    border-radius: 6px;
    color: #C4C4E0;
}

QMenu::item:selected {
    background-color: rgba(108, 99, 255, 0.2);
    color: #A78BFA;
}

QMenu::separator {
    background-color: #2A2A45;
    height: 1px;
    margin: 4px 8px;
}

/* ===== TOOLTIP ===== */
QToolTip {
    background-color: #1A1A2E;
    border: 1px solid #6C63FF;
    border-radius: 6px;
    color: #E8E8F0;
    padding: 6px 10px;
}

/* ===== SPLITTER ===== */
QSplitter::handle {
    background-color: #1E1E30;
    width: 1px;
}

/* ===== PROGRESS BAR ===== */
QProgressBar {
    background-color: #1A1A2E;
    border: none;
    border-radius: 4px;
    height: 6px;
    text-align: center;
}

QProgressBar::chunk {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #6C63FF, stop:1 #A78BFA);
    border-radius: 4px;
}

/* ===== CHECK BOX ===== */
QCheckBox {
    color: #C4C4E0;
    spacing: 8px;
}

QCheckBox::indicator {
    width: 16px;
    height: 16px;
    border-radius: 4px;
    border: 2px solid #4A4A78;
    background-color: transparent;
}

QCheckBox::indicator:checked {
    background-color: #6C63FF;
    border-color: #6C63FF;
}

/* ===== SPLITTER ===== */
QSplitter::handle:horizontal {
    width: 2px;
    background-color: #1E1E30;
}

/* ===== TAG LABEL ===== */
#tag_label {
    background-color: rgba(108, 99, 255, 0.2);
    color: #A78BFA;
    border-radius: 4px;
    padding: 2px 8px;
    font-size: 11px;
}
"""


LIGHT_THEME = """
QWidget {
    background-color: #F5F5FA;
    color: #1A1A2E;
    font-family: 'Segoe UI', 'SF Pro Display', Arial, sans-serif;
    font-size: 13px;
    selection-background-color: #6C63FF;
    selection-color: #FFFFFF;
}

QMainWindow {
    background-color: #F5F5FA;
}

#sidebar {
    background-color: #FFFFFF;
    border-right: 1px solid #E0E0F0;
    min-width: 220px;
    max-width: 280px;
}

#sidebar_header {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
        stop:0 #6C63FF, stop:1 #A78BFA);
    padding: 20px 16px;
}

#app_title {
    color: #FFFFFF;
    font-size: 20px;
    font-weight: 700;
}

#app_subtitle {
    color: rgba(255,255,255,0.8);
    font-size: 11px;
}

#nav_button {
    background-color: transparent;
    border: none;
    border-radius: 10px;
    padding: 10px 14px;
    text-align: left;
    color: #6868A0;
    font-size: 13px;
    margin: 2px 8px;
}

#nav_button:hover {
    background-color: rgba(108, 99, 255, 0.08);
    color: #6C63FF;
}

#nav_button[active="true"] {
    background-color: rgba(108, 99, 255, 0.12);
    color: #6C63FF;
    font-weight: 600;
    border-left: 3px solid #6C63FF;
}

#note_list_panel {
    background-color: #FAFAFF;
    border-right: 1px solid #E0E0F0;
    min-width: 260px;
    max-width: 340px;
}

#panel_header {
    background-color: #FAFAFF;
    padding: 16px;
    border-bottom: 1px solid #E0E0F0;
}

#panel_title {
    color: #1A1A2E;
    font-size: 18px;
    font-weight: 700;
}

#note_card {
    background-color: #FFFFFF;
    border: 1px solid #E8E8F5;
    border-radius: 12px;
    padding: 12px 14px;
    margin: 4px 8px;
}

#note_card:hover {
    border-color: #6C63FF;
    background-color: #FAFAFF;
}

#note_card[selected="true"] {
    background-color: rgba(108, 99, 255, 0.06);
    border-color: #6C63FF;
}

#note_card_title {
    color: #1A1A2E;
    font-size: 14px;
    font-weight: 600;
}

#note_card_preview {
    color: #8888B0;
    font-size: 12px;
}

#note_card_date {
    color: #AAAACC;
    font-size: 11px;
}

#editor_panel {
    background-color: #F5F5FA;
}

#editor_toolbar {
    background-color: #FFFFFF;
    border-bottom: 1px solid #E0E0F0;
    padding: 6px 12px;
}

#toolbar_btn {
    background-color: transparent;
    border: none;
    border-radius: 6px;
    padding: 5px 8px;
    color: #8888B0;
    min-width: 28px;
    min-height: 28px;
}

#toolbar_btn:hover {
    background-color: rgba(108, 99, 255, 0.1);
    color: #6C63FF;
}

#toolbar_btn:checked {
    background-color: rgba(108, 99, 255, 0.15);
    color: #6C63FF;
}

QTextEdit#main_editor {
    background-color: #FFFFFF;
    border: none;
    color: #1A1A2E;
    font-size: 15px;
    padding: 24px 40px;
}

#note_title_edit {
    background-color: transparent;
    border: none;
    border-bottom: 2px solid #E0E0F0;
    color: #1A1A2E;
    font-size: 26px;
    font-weight: 700;
    padding: 16px 40px 12px 40px;
}

#note_title_edit:focus {
    border-bottom-color: #6C63FF;
}

#search_bar {
    background-color: #FFFFFF;
    border: 1px solid #E0E0F0;
    border-radius: 10px;
    padding: 8px 14px 8px 36px;
    color: #1A1A2E;
    font-size: 13px;
}

#search_bar:focus {
    border-color: #6C63FF;
}

QPushButton#primary_btn {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #6C63FF, stop:1 #A78BFA);
    color: white;
    border: none;
    border-radius: 10px;
    padding: 10px 22px;
    font-weight: 600;
}

QPushButton#primary_btn:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #7C73FF, stop:1 #B79BFF);
}

QPushButton#danger_btn {
    background-color: transparent;
    color: #FF6584;
    border: 1px solid #FF6584;
    border-radius: 10px;
    padding: 8px 18px;
}

QPushButton#icon_btn {
    background-color: transparent;
    border: none;
    border-radius: 8px;
    padding: 6px;
    color: #8888B0;
}

QPushButton#icon_btn:hover {
    background-color: rgba(108, 99, 255, 0.1);
    color: #6C63FF;
}

QScrollBar:vertical {
    background: transparent;
    width: 6px;
}

QScrollBar::handle:vertical {
    background: #D0D0E8;
    border-radius: 3px;
    min-height: 30px;
}

QScrollBar::handle:vertical:hover {
    background: #6C63FF;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}

QScrollBar:horizontal {
    background: transparent;
    height: 6px;
}

QScrollBar::handle:horizontal {
    background: #D0D0E8;
    border-radius: 3px;
}

#status_bar {
    background-color: #FFFFFF;
    border-top: 1px solid #E0E0F0;
    padding: 4px 16px;
    color: #AAAACC;
    font-size: 11px;
}

QDialog {
    background-color: #FFFFFF;
}

QComboBox {
    background-color: #FFFFFF;
    border: 1px solid #E0E0F0;
    border-radius: 8px;
    padding: 6px 12px;
    color: #1A1A2E;
}

QComboBox:hover {
    border-color: #6C63FF;
}

QComboBox QAbstractItemView {
    background-color: #FFFFFF;
    border: 1px solid #E0E0F0;
    selection-background-color: #6C63FF;
    color: #1A1A2E;
}

QLineEdit {
    background-color: #FFFFFF;
    border: 1px solid #E0E0F0;
    border-radius: 8px;
    padding: 8px 12px;
    color: #1A1A2E;
}

QLineEdit:focus {
    border-color: #6C63FF;
}

QMenu {
    background-color: #FFFFFF;
    border: 1px solid #E0E0F0;
    border-radius: 10px;
    padding: 6px;
}

QMenu::item {
    padding: 8px 20px;
    border-radius: 6px;
    color: #1A1A2E;
}

QMenu::item:selected {
    background-color: rgba(108, 99, 255, 0.1);
    color: #6C63FF;
}

QToolTip {
    background-color: #1A1A2E;
    border: none;
    border-radius: 6px;
    color: #FFFFFF;
    padding: 6px 10px;
}

QSplitter::handle:horizontal {
    width: 2px;
    background-color: #E0E0F0;
}

QCheckBox {
    color: #1A1A2E;
    spacing: 8px;
}

QCheckBox::indicator {
    width: 16px;
    height: 16px;
    border-radius: 4px;
    border: 2px solid #D0D0E8;
    background-color: transparent;
}

QCheckBox::indicator:checked {
    background-color: #6C63FF;
    border-color: #6C63FF;
}

#tag_label {
    background-color: rgba(108, 99, 255, 0.1);
    color: #6C63FF;
    border-radius: 4px;
    padding: 2px 8px;
    font-size: 11px;
}

QTabBar::tab {
    background-color: transparent;
    color: #8888B0;
    padding: 8px 16px;
    border-radius: 6px;
}

QTabBar::tab:selected {
    background-color: rgba(108, 99, 255, 0.12);
    color: #6C63FF;
}

QProgressBar {
    background-color: #E8E8F5;
    border: none;
    border-radius: 4px;
    height: 6px;
}

QProgressBar::chunk {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #6C63FF, stop:1 #A78BFA);
    border-radius: 4px;
}
"""


def get_theme(theme_name: str) -> str:
    """Return the stylesheet for the given theme."""
    if theme_name == "light":
        return LIGHT_THEME
    return DARK_THEME
