import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scrapex import database


class DatabaseTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test.sqlite"
        self.path_patcher = patch.object(database, "DB_PATH", self.db_path)
        self.path_patcher.start()
        database.initialize_database()

    def tearDown(self):
        self.path_patcher.stop()
        self.temp_dir.cleanup()

    def test_save_and_load_products(self):
        record = {
            "title": "Test book",
            "price": 10.5,
            "rating": "5 stars",
            "stock": "In stock",
            "category": "Books",
            "url": "https://example.test/book",
            "scraped_at": "2026-01-01T00:00:00+00:00",
        }
        self.assertEqual(database.save_products([record]), 1)
        frame = database.load_products()
        self.assertEqual(len(frame), 1)
        self.assertEqual(frame.iloc[0]["title"], "Test book")

    def test_duplicate_url_updates_existing_record(self):
        record = {
            "title": "Old title", "price": 4.0, "rating": "Unknown",
            "stock": "In stock", "category": "Books",
            "url": "https://example.test/same", "scraped_at": "2026-01-01",
        }
        database.save_products([record])
        record["title"] = "Updated title"
        database.save_products([record])
        frame = database.load_products()
        self.assertEqual(len(frame), 1)
        self.assertEqual(frame.iloc[0]["title"], "Updated title")

    def test_activity_log(self):
        database.add_log("Test", "Database test")
        logs = database.load_logs()
        self.assertEqual(len(logs), 1)
        self.assertEqual(logs.iloc[0]["action"], "Test")


if __name__ == "__main__":
    unittest.main()
