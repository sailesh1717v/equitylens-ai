import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch

from intelligence.watchlist_manager import (
    load_watchlist,
    save_watchlist,
    add_company,
    remove_company,
)

class TestWatchlistManager(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.watchlist_file = Path(self.temp_dir.name) / "watchlist.json"
        self.patcher = patch(
            "intelligence.watchlist_manager.WATCHLIST_FILE",
            self.watchlist_file,
        )
        self.patcher.start()

    def tearDown(self):
        self.patcher.stop()
        self.temp_dir.cleanup()

    def test_add_company(self):
        self.assertTrue(add_company("INFY"))
        self.assertEqual(load_watchlist(), ["INFY"])

    def test_duplicate_company(self):
        add_company("INFY")
        self.assertFalse(add_company("infy"))
        self.assertEqual(load_watchlist(), ["INFY"])

    def test_remove_company(self):
        add_company("INFY")
        self.assertTrue(remove_company("INFY"))
        self.assertEqual(load_watchlist(), [])

    def test_remove_missing_company(self):
        self.assertFalse(remove_company("TCS"))

    def test_save_and_load(self):
        save_watchlist(["INFY", "TCS"])
        self.assertEqual(load_watchlist(), ["INFY", "TCS"])


if __name__ == "__main__":
    unittest.main()