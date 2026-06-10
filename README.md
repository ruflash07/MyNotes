# 📝 My Notes

**My Notes** is a production-ready, feature-rich desktop note-taking application built with Python 3.12+ and PyQt6. It features a modern dark/light UI with glassmorphism effects, a rich text editor, categories, tags, export/import, backups, and security features.

---

## 🚀 Quick Start

### 1. Prerequisites
- Python 3.12 or newer
- pip

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the App

```bash
python main.py
```

---

## 🗂️ Project Structure

```
MyNotes/
├── main.py                  # Entry point
├── requirements.txt
├── README.md
├── database/
│   ├── schema.sql           # SQLite schema
│   └── mynotes.db           # Created on first run
├── exports/                 # Exported notes
├── backups/                 # Backup files
├── assets/                  # App assets
├── icons/                   # Icon files
└── src/
    ├── ui/
    │   ├── main_window.py       # Main window
    │   ├── splash_screen.py     # Splash screen
    │   ├── rich_text_editor.py  # Editor widget
    │   ├── note_card_widget.py  # Note list card
    │   ├── settings_dialog.py   # Settings dialog
    │   ├── dialogs.py           # Export/Import/Share dialogs
    │   └── themes.py            # Dark & Light themes
    ├── models/
    │   ├── note_model.py        # Note data model & DB ops
    │   ├── category_model.py    # Category & Tag models
    │   └── settings_model.py    # Settings model
    ├── controllers/
    │   └── notes_controller.py  # MVC controller
    ├── database/
    │   └── db_manager.py        # SQLite manager (singleton)
    └── services/
        ├── export_service.py    # Export: TXT/PDF/DOCX/HTML/MD/JSON
        ├── import_service.py    # Import: TXT/PDF/DOCX/HTML/MD/JSON
        ├── backup_service.py    # Backup & restore
        ├── share_service.py     # Share via email/clipboard
        └── security_service.py # Password & encryption
```

---

## ✨ Features

### Notes Management
- Create, edit, delete, duplicate, pin, archive, favorite notes
- Trash system with restore & permanent delete
- Auto-save every 30 seconds (configurable)
- Version history for every note

### Rich Text Editor
- Bold, Italic, Underline, Strikethrough
- Text highlight & color picker
- Font family & size selector
- Bullet & numbered lists
- Alignment (left / center / right)
- Insert tables, hyperlinks, horizontal rules
- Word count, character count, reading time

### Organization
- Categories with custom colors
- Tags system
- Smart filters: All, Favorites, Recent, Archived, Trash

### Search
- Instant search across titles and content
- Filter by category, tags, date

### Export Formats
| Format | Description |
|--------|-------------|
| TXT    | Plain text |
| PDF    | Professional PDF via reportlab |
| DOCX   | Microsoft Word via python-docx |
| HTML   | Web page |
| Markdown | .md file |
| JSON   | Structured data |

### Import Formats
TXT, Markdown, HTML, JSON, PDF (via pdfplumber), DOCX

### Security
- Application password lock (SHA-256 hashed)
- Per-note locking
- Optional content encryption (via `cryptography` package)

### Backup
- Auto backup (configurable interval)
- Manual backup
- Backup history with restore
- Auto-cleanup of old backups

---

## ⌨️ Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl+N` | New Note |
| `Ctrl+S` | Save Note |
| `Ctrl+F` | Search |
| `Ctrl+E` | Export |
| `Ctrl+I` | Import |
| `Ctrl+B` | Backup Manager |
| `Ctrl+,` | Settings |
| `Ctrl+B` | Bold |
| `Ctrl+I` | Italic |
| `Ctrl+U` | Underline |

---

## 🎨 Themes
- **Dark Mode** (default) — deep navy/purple palette
- **Light Mode** — clean white/lavender palette
- Toggle with the button in the sidebar bottom

---

## 🛠️ Requirements

```
PyQt6>=6.6.0
python-docx>=1.1.0
reportlab>=4.1.0
Pillow>=10.2.0
cryptography>=42.0.0
markdown>=3.5.2
beautifulsoup4>=4.12.3
lxml>=5.1.0
SpeechRecognition>=3.10.1
pytesseract>=0.3.10
pyttsx3>=2.90
python-dateutil>=2.8.2
pyperclip>=1.8.2
requests>=2.31.0
```

> **Note:** The app runs with just `PyQt6` installed. All other packages enable optional features (PDF export, DOCX, import, voice notes, etc.) and degrade gracefully when not installed.

---

## 📦 Packaging (Windows EXE)

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name "MyNotes" main.py
```

---

## 🐛 Troubleshooting

**App doesn't start:** Make sure PyQt6 is installed: `pip install PyQt6`

**PDF export fails:** Install reportlab: `pip install reportlab`

**DOCX export fails:** Install python-docx: `pip install python-docx`

**Database error:** Delete `database/mynotes.db` to reset (will lose data)

---

## 📄 License

MIT License — Free to use, modify, and distribute.
