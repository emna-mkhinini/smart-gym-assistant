import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from rythme import conseil_rythme


class TestRythme(unittest.TestCase):
    def test_trop_rapide(self):
        self.assertEqual(conseil_rythme(0.5), "Ralentissez le mouvement")

    def test_trop_lent(self):
        self.assertEqual(conseil_rythme(8), "Gardez un rythme regulier")

    def test_bon_rythme(self):
        self.assertIsNone(conseil_rythme(2))


if __name__ == "__main__":
    unittest.main()
