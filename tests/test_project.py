"""Unit test wrapper executing tests/test_pipeline.py under unittest discovery."""

import unittest
from tests.test_pipeline import run_all_tests


class TestFinPulsePipeline(unittest.TestCase):
    def test_full_pipeline_assertions(self) -> None:
        all_passed, results = run_all_tests()
        failed = [r for r in results if r["status"] != "PASS"]
        self.assertTrue(all_passed, f"Failed pipeline assertions: {failed}")


if __name__ == "__main__":
    unittest.main()
