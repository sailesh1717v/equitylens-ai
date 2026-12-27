import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch
from intelligence.quarterly_results_store import save_quarterly_results,load_quarterly_results

class TestQuarterlyResultsStore(unittest.TestCase):

    def test_save_and_load(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            test_file = Path(temp_dir) / "results.json"

            with patch(
                "intelligence.quarterly_results_store.RESULTS_FILE",
                test_file,
            ):
                data = {"INFY": {"status": "success"}}

                save_quarterly_results(data)
                loaded = load_quarterly_results()

                self.assertEqual(
                    loaded,
                    {
                        "INFY": {
                            "status": "success",
                            "history": [{"status": "success"}],
                        }
                    },
                )

    def test_missing_file(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            test_file = Path(temp_dir) / "missing.json"

            with patch(
                "intelligence.quarterly_results_store.RESULTS_FILE",
                test_file,
            ):
                self.assertEqual(load_quarterly_results(), {})


if __name__ == "__main__":
    unittest.main()