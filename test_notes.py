"""
MyNotes - Basic Tests
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import unittest
import tempfile
import shutil


class TestNoteModel(unittest.TestCase):

    def setUp(self):
        # Use temp directory for test DB
        self.test_dir = tempfile.mkdtemp()
        os.chdir(self.test_dir)
        os.makedirs("database", exist_ok=True)
        # Copy schema
        schema_src = os.path.join(os.path.dirname(__file__), "..", "database", "schema.sql")
        if os.path.exists(schema_src):
            shutil.copy(schema_src, "database/schema.sql")

    def tearDown(self):
        from src.database.db_manager import DatabaseManager
        DatabaseManager().close()
        os.chdir(os.path.dirname(__file__))

    def test_create_note(self):
        from src.models.note_model import Note, NoteModel
        model = NoteModel()
        note = Note(title="Test Note", content="Hello World")
        note_id = model.create(note)
        self.assertIsNotNone(note_id)
        self.assertGreater(note_id, 0)

    def test_get_note(self):
        from src.models.note_model import Note, NoteModel
        model = NoteModel()
        note = Note(title="Test Note 2", content="Test content")
        note_id = model.create(note)
        fetched = model.get_by_id(note_id)
        self.assertIsNotNone(fetched)
        self.assertEqual(fetched.title, "Test Note 2")

    def test_update_note(self):
        from src.models.note_model import Note, NoteModel
        model = NoteModel()
        note = Note(title="Original", content="Original content")
        note_id = model.create(note)
        note.id = note_id
        note.title = "Updated"
        model.update(note)
        fetched = model.get_by_id(note_id)
        self.assertEqual(fetched.title, "Updated")

    def test_trash_restore(self):
        from src.models.note_model import Note, NoteModel
        model = NoteModel()
        note = Note(title="Trash Test")
        note_id = model.create(note)
        model.trash(note_id)
        trashed = model.get_by_id(note_id)
        self.assertTrue(trashed.is_trashed)
        model.restore(note_id)
        restored = model.get_by_id(note_id)
        self.assertFalse(restored.is_trashed)

    def test_search(self):
        from src.models.note_model import Note, NoteModel
        model = NoteModel()
        model.create(Note(title="Python Tips", content="Python is great"))
        model.create(Note(title="JavaScript Notes", content="JS async await"))
        results = model.search("Python")
        self.assertGreater(len(results), 0)
        self.assertEqual(results[0].title, "Python Tips")


class TestExportService(unittest.TestCase):

    def setUp(self):
        self.test_dir = tempfile.mkdtemp()
        os.makedirs(os.path.join(self.test_dir, "exports"), exist_ok=True)

    def tearDown(self):
        shutil.rmtree(self.test_dir, ignore_errors=True)

    def _make_note(self):
        from src.models.note_model import Note
        return Note(
            id=1, title="Test Export Note",
            content="This is test content for export.",
            content_html="<p>This is test content for export.</p>",
            word_count=7,
        )

    def test_export_txt(self):
        from src.services.export_service import ExportService
        svc = ExportService()
        svc.exports_dir = __import__("pathlib").Path(self.test_dir) / "exports"
        note = self._make_note()
        path = svc.export_txt(note)
        self.assertTrue(os.path.exists(path))
        with open(path) as f:
            content = f.read()
        self.assertIn("Test Export Note", content)

    def test_export_html(self):
        from src.services.export_service import ExportService
        svc = ExportService()
        svc.exports_dir = __import__("pathlib").Path(self.test_dir) / "exports"
        note = self._make_note()
        path = svc.export_html(note)
        self.assertTrue(os.path.exists(path))

    def test_export_markdown(self):
        from src.services.export_service import ExportService
        svc = ExportService()
        svc.exports_dir = __import__("pathlib").Path(self.test_dir) / "exports"
        note = self._make_note()
        path = svc.export_markdown(note)
        self.assertTrue(os.path.exists(path))
        with open(path) as f:
            content = f.read()
        self.assertIn("# Test Export Note", content)

    def test_export_json(self):
        import json
        from src.services.export_service import ExportService
        svc = ExportService()
        svc.exports_dir = __import__("pathlib").Path(self.test_dir) / "exports"
        note = self._make_note()
        path = svc.export_json(note)
        self.assertTrue(os.path.exists(path))
        with open(path) as f:
            data = json.load(f)
        self.assertEqual(data["title"], "Test Export Note")


if __name__ == "__main__":
    unittest.main()
