"""
MyNotes - Security Service
Handles password locking, PIN lock, and encryption.
"""

import hashlib
import secrets
import logging
from src.models.settings_model import SettingsModel

logger = logging.getLogger(__name__)


class SecurityService:
    """Service for application security features."""

    def __init__(self):
        self.settings = SettingsModel()

    def set_password(self, password: str) -> bool:
        """Set application password."""
        if not password:
            self.settings.set("app_password", "")
            return True
        hashed = self._hash_password(password)
        self.settings.set("app_password", hashed)
        return True

    def verify_password(self, password: str) -> bool:
        """Verify application password."""
        stored = self.settings.get("app_password", "")
        if not stored:
            return True  # No password set
        return self._hash_password(password) == stored

    def has_password(self) -> bool:
        """Check if password is set."""
        return bool(self.settings.get("app_password", ""))

    def set_note_lock(self, note_id: int, locked: bool):
        """Lock/unlock a specific note."""
        from src.database.db_manager import DatabaseManager
        db = DatabaseManager()
        db.execute("UPDATE notes SET is_locked=? WHERE id=?", (int(locked), note_id))

    def verify_note_access(self, password: str) -> bool:
        """Verify password to access a locked note."""
        return self.verify_password(password)

    def _hash_password(self, password: str) -> str:
        """Hash password with SHA-256 + salt."""
        salt = "mynotes_v1_"
        return hashlib.sha256((salt + password).encode()).hexdigest()

    def encrypt_content(self, content: str) -> str:
        """Basic encryption (requires cryptography package)."""
        try:
            from cryptography.fernet import Fernet
            key = self._get_or_create_key()
            f = Fernet(key)
            return f.encrypt(content.encode()).decode()
        except ImportError:
            return content

    def decrypt_content(self, encrypted: str) -> str:
        """Decrypt content."""
        try:
            from cryptography.fernet import Fernet
            key = self._get_or_create_key()
            f = Fernet(key)
            return f.decrypt(encrypted.encode()).decode()
        except Exception:
            return encrypted

    def _get_or_create_key(self) -> bytes:
        from cryptography.fernet import Fernet
        stored_key = self.settings.get("encryption_key", "")
        if stored_key:
            return stored_key.encode()
        key = Fernet.generate_key()
        self.settings.set("encryption_key", key.decode())
        return key
