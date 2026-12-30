import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from objectif import message_objectif


class TestObjectif(unittest.TestCase):
    def test_pas_encore(self):
        self.assertEqual(message_objectif(7, 10), "Encore 3 répétition(s)")

    def test_atteint(self):
        self.assertEqual(message_objectif(10, 10), "Objectif atteint !")

    def test_depasse(self):
        self.assertEqual(message_objectif(12, 10), "Objectif atteint !")


if __name__ == "__main__":
    unittest.main()
