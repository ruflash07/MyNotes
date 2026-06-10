"""
MyNotes - Settings Model
Manages application settings stored in SQLite.
"""

from src.database.db_manager import DatabaseManager


class SettingsModel:
    _cache: dict = {}

    def __init__(self):
        self.db = DatabaseManager()
        self._load_cache()

    def _load_cache(self):
        rows = self.db.fetchall("SELECT key, value FROM settings")
        self._cache = {row["key"]: row["value"] for row in rows}

    def get(self, key: str, default=None):
        return self._cache.get(key, default)

    def set(self, key: str, value):
        str_value = str(value)
        self.db.execute(
            "INSERT OR REPLACE INTO settings (key, value, updated_at) VALUES (?, ?, CURRENT_TIMESTAMP)",
            (key, str_value),
        )
        self._cache[key] = str_value

    def get_bool(self, key: str, default=False) -> bool:
        val = self.get(key)
        if val is None:
            return default
        return val.lower() in ("true", "1", "yes")

    def get_int(self, key: str, default=0) -> int:
        val = self.get(key)
        try:
            return int(val) if val is not None else default
        except (ValueError, TypeError):
            return default

    def get_all(self) -> dict:
        return dict(self._cache)

    def reset_to_defaults(self):
        defaults = {
            "theme": "dark",
            "font_family": "Segoe UI",
            "font_size": "14",
            "auto_save": "true",
            "auto_save_interval": "30",
            "auto_backup": "true",
            "auto_backup_interval": "86400",
            "language": "en",
            "show_word_count": "true",
        }
        for k, v in defaults.items():
            self.set(k, v)
