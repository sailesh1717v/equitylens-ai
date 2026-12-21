import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import pandas as pd
from market_intelligence import market_cache
from market_intelligence import market_batch_fetcher

class TestMarketBatchFetcher(unittest.TestCase):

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

    @patch("market_intelligence.market_batch_fetcher.yf.download")
    def test_first_fetch_downloads_and_caches(self, mock_download):

        mock_download.return_value = self.history

        result = market_batch_fetcher.fetch_market_batch(
            ["INFY.NS"],
        )

        self.assertIn("INFY.NS", result)
        mock_download.assert_called_once()

        cache_file = self.cache_path / "INFY.csv"

        self.assertTrue(cache_file.exists())

    @patch("market_intelligence.market_batch_fetcher.yf.download")
    def test_second_fetch_uses_cache(self, mock_download):

        market_cache.save_cached_history(
            "INFY.NS",
            self.history,
        )

        result = market_batch_fetcher.fetch_market_batch(
            ["INFY.NS"],
        )

        self.assertIn("INFY.NS", result)
        mock_download.assert_not_called()

    @patch("market_intelligence.market_batch_fetcher.yf.download")
    def test_missing_data_returns_empty_result(self, mock_download):

        mock_download.return_value = pd.DataFrame()

        result = market_batch_fetcher.fetch_market_batch(
            ["INFY.NS"],
        )

        self.assertEqual(result, {})
        self.assertEqual(mock_download.call_count, 2)


if __name__ == "__main__":
    unittest.main()
