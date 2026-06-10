"""
MyNotes - Database Manager
Handles all SQLite database operations using the singleton pattern.
"""

import sqlite3
import os
import logging
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)


class DatabaseManager:
    """Singleton database manager for MyNotes application."""

    _instance: Optional["DatabaseManager"] = None
    _connection: Optional[sqlite3.Connection] = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if self._connection is None:
            self._initialize()

    def _initialize(self):
        """Initialize the database connection and create tables."""
        db_dir = Path("database")
        db_dir.mkdir(exist_ok=True)
        db_path = db_dir / "mynotes.db"

        self._connection = sqlite3.connect(
            str(db_path),
            check_same_thread=False,
            detect_types=sqlite3.PARSE_DECLTYPES | sqlite3.PARSE_COLNAMES,
        )
        self._connection.row_factory = sqlite3.Row
        self._connection.execute("PRAGMA foreign_keys = ON")
        self._connection.execute("PRAGMA journal_mode = WAL")
        self._run_schema()
        logger.info(f"Database initialized at {db_path}")

    def _run_schema(self):
        """Execute the SQL schema file."""
        schema_path = Path("database/schema.sql")
        if schema_path.exists():
            with open(schema_path, "r") as f:
                sql = f.read()
            # Execute each statement individually
            for statement in sql.split(";"):
                statement = statement.strip()
                if statement:
                    try:
                        self._connection.execute(statement)
                    except sqlite3.OperationalError:
                        pass  # Table/trigger already exists
            self._connection.commit()

    @property
    def conn(self) -> sqlite3.Connection:
        return self._connection

    def execute(self, query: str, params=()) -> sqlite3.Cursor:
        """Execute a query and return cursor."""
        try:
            cursor = self._connection.execute(query, params)
            self._connection.commit()
            return cursor
        except Exception as e:
            logger.error(f"DB Error: {e}\nQuery: {query}\nParams: {params}")
            self._connection.rollback()
            raise

    def fetchall(self, query: str, params=()) -> list:
        """Execute a SELECT query and return all rows."""
        cursor = self._connection.execute(query, params)
        return [dict(row) for row in cursor.fetchall()]

    def fetchone(self, query: str, params=()) -> Optional[dict]:
        """Execute a SELECT query and return one row."""
        cursor = self._connection.execute(query, params)
        row = cursor.fetchone()
        return dict(row) if row else None

    def close(self):
        """Close the database connection."""
        if self._connection:
            self._connection.close()
            self._connection = None
            DatabaseManager._instance = None
