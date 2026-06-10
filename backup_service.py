"""
MyNotes - Backup Service
Handles automatic and manual backups of the database.
"""

import shutil
import json
import logging
from pathlib import Path
from datetime import datetime
from typing import List, Dict

logger = logging.getLogger(__name__)


class BackupService:
    """Service for managing application backups."""

    def __init__(self):
        self.backup_dir = Path("backups")
        self.backup_dir.mkdir(exist_ok=True)
        self.db_path = Path("database/mynotes.db")

    def create_backup(self, is_auto: bool = False) -> str:
        """Create a backup of the database."""
        if not self.db_path.exists():
            raise FileNotFoundError("Database not found")

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        prefix = "auto" if is_auto else "manual"
        backup_filename = f"mynotes_{prefix}_{timestamp}.db"
        backup_path = self.backup_dir / backup_filename

        shutil.copy2(str(self.db_path), str(backup_path))

        file_size = backup_path.stat().st_size
        logger.info(f"Backup created: {backup_path} ({file_size} bytes)")

        # Record in database
        try:
            from src.database.db_manager import DatabaseManager
            db = DatabaseManager()
            # Get note count
            row = db.fetchone("SELECT COUNT(*) as c FROM notes WHERE is_trashed=0")
            note_count = row["c"] if row else 0
            db.execute(
                """INSERT INTO backup_history (filename, file_path, file_size, note_count, is_auto)
                   VALUES (?, ?, ?, ?, ?)""",
                (backup_filename, str(backup_path), file_size, note_count, int(is_auto)),
            )
            # Clean old auto backups
            self._cleanup_old_backups(db)
        except Exception as e:
            logger.warning(f"Could not record backup in DB: {e}")

        return str(backup_path)

    def restore_backup(self, backup_path: str) -> bool:
        """Restore a backup."""
        backup = Path(backup_path)
        if not backup.exists():
            raise FileNotFoundError(f"Backup not found: {backup_path}")

        # Close the current connection first
        from src.database.db_manager import DatabaseManager
        db = DatabaseManager()
        db.close()

        # Copy backup over current DB
        shutil.copy2(str(backup), str(self.db_path))
        logger.info(f"Restored backup: {backup_path}")
        return True

    def get_backup_list(self) -> List[Dict]:
        """Get list of all backups."""
        try:
            from src.database.db_manager import DatabaseManager
            db = DatabaseManager()
            return db.fetchall(
                "SELECT * FROM backup_history ORDER BY created_at DESC LIMIT 50"
            )
        except Exception:
            # Fall back to filesystem scan
            backups = []
            for f in sorted(self.backup_dir.glob("*.db"), reverse=True):
                stat = f.stat()
                backups.append({
                    "filename": f.name,
                    "file_path": str(f),
                    "file_size": stat.st_size,
                    "created_at": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                    "is_auto": 1 if "auto" in f.name else 0,
                })
            return backups

    def delete_backup(self, backup_path: str):
        """Delete a backup file."""
        p = Path(backup_path)
        if p.exists():
            p.unlink()
        try:
            from src.database.db_manager import DatabaseManager
            db = DatabaseManager()
            db.execute("DELETE FROM backup_history WHERE file_path=?", (backup_path,))
        except Exception:
            pass

    def _cleanup_old_backups(self, db, max_backups: int = 10):
        """Remove oldest auto-backups beyond the limit."""
        rows = db.fetchall(
            "SELECT id, file_path FROM backup_history WHERE is_auto=1 ORDER BY created_at DESC"
        )
        if len(rows) > max_backups:
            to_delete = rows[max_backups:]
            for row in to_delete:
                try:
                    Path(row["file_path"]).unlink(missing_ok=True)
                    db.execute("DELETE FROM backup_history WHERE id=?", (row["id"],))
                except Exception:
                    pass

    def get_backup_size_str(self, size_bytes: int) -> str:
        """Format file size as human-readable string."""
        if size_bytes < 1024:
            return f"{size_bytes} B"
        elif size_bytes < 1024 * 1024:
            return f"{size_bytes / 1024:.1f} KB"
        else:
            return f"{size_bytes / (1024 * 1024):.1f} MB"
