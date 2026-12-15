import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from update import parse_yahoo, pct_change, validate  # noqa: E402


class TestUpdate(unittest.TestCase):
    def test_pct_change(self):
        self.assertEqual(pct_change(110, 100), 10.0)
        self.assertIsNone(pct_change(110, None))

    def test_parse_yahoo_skips_nulls(self):
        payload = {"chart": {"result": [{
            "timestamp": [1765411200, 1765497600, 1765584000],
            "indicators": {"quote": [{"close": [0.91, None, 0.906]}]},
        }]}}
        price, _, change, history = parse_yahoo(payload)
        self.assertEqual(price, 0.906)
        self.assertEqual(len(history), 2)
        self.assertEqual(change, -0.44)

    def test_validate_requires_dates(self):
        bad = {"holdings": [{"id": "x", "price": 1, "as_of": None}] * 4}
        with self.assertRaises(AssertionError):
            validate(bad)


if __name__ == "__main__":
    unittest.main()
