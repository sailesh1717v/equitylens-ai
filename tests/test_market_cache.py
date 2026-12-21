import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import pandas as pd
from market_intelligence import market_cache

class TestMarketCache(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.cache_path = Path(self.temp_dir.name)

        self.cache_patch = patch.object(
            market_cache,
            "CACHE_DIR",
            self.cache_path,
        )
        self.cache_patch.start()

        self.history = pd.DataFrame(
            {
                "Open": [100, 101, 102],
                "High": [105, 106, 107],
                "Low": [98, 99, 100],
                "Close": [103, 104, 105],
                "Volume": [1000, 1200, 1500],
            },
            index=pd.date_range(
                "2026-01-01",
                periods=3,
                freq="D",
            ),
        )

    def tearDown(self):
        self.cache_patch.stop()
        self.temp_dir.cleanup()

    def test_save_and_load_history(self):
        market_cache.save_cached_history(
            "INFY.NS",
            self.history,
        )

        loaded = market_cache.get_cached_history("INFY.NS")

        self.assertIsNotNone(loaded)
        self.assertEqual(len(loaded), 3)
        self.assertEqual(
            list(loaded.columns),
            list(self.history.columns),
        )

    def test_missing_cache_returns_none(self):
        result = market_cache.get_cached_history("TCS.NS")

        self.assertIsNone(result)

    def test_expired_cache_returns_none(self):
        market_cache.save_cached_history(
            "INFY.NS",
            self.history,
        )

        with patch.object(
            market_cache,
            "CACHE_TTL_HOURS",
            0,
        ):
            result = market_cache.get_cached_history("INFY.NS")

        self.assertIsNone(result)

    def test_clear_cache_removes_csv_files(self):
        market_cache.save_cached_history(
            "INFY.NS",
            self.history,
        )

        market_cache.clear_market_cache()

        self.assertEqual(
            list(self.cache_path.glob("*.csv")),
            [],
        )

    def test_empty_history_is_not_saved(self):
        empty_history = pd.DataFrame()

        market_cache.save_cached_history(
            "INFY.NS",
            empty_history,
        )

        self.assertEqual(
            list(self.cache_path.glob("*.csv")),
            [],
        )


if __name__ == "__main__":
    unittest.main()
