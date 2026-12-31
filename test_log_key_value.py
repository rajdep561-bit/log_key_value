import tempfile
import unittest
from pathlib import Path

from log_key_value import LogKV


class Exercise1(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "data.log"
        self.db = LogKV(self.path)

    def test_1_get_returns_what_was_set(self):
        self.db.set("city", "Paris")
        self.assertEqual(self.db.get("city"), "Paris")

    def test_2_newest_value_wins(self):
        self.db.set("city", "Paris")
        self.db.set("name", "Ada")
        self.db.set("city", "Rome")
        self.assertEqual(self.db.get("city"), "Rome")
        self.assertEqual(self.db.get("name"), "Ada")

    def test_3_old_writes_stay_in_the_log(self):
        self.db.set("city", "Paris")
        before = self.path.read_bytes()
        self.db.set("city", "Rome")
        after = self.path.read_bytes()
        self.assertTrue(after.startswith(before), "earlier bytes were changed")
        self.assertEqual(len(after.splitlines()), 2)

    def test_4_data_survives_a_restart(self):
        self.db.set("city", "Paris")
        self.assertEqual(LogKV(self.path).get("city"), "Paris")

    def test_5_missing_key_returns_none(self):
        self.assertIsNone(self.db.get("city"))  # no log file exists yet
        self.db.set("name", "Ada")
        self.assertIsNone(self.db.get("city"))

    def test_6_awkward_text_is_safe(self):
        value = 'line one\nline two, "quoted", café'
        self.db.set("note", value)
        self.assertEqual(self.db.get("note"), value)

class Exercise2(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "data.log"
        self.db = LogKV(self.path)
        self.db.set("city", "Paris")  # starts at byte 0
        self.db.set("name", "Ada")    # starts at byte 34
        self.db.set("city", "Rome")   # starts at byte 66

    def test_7_set_records_where_each_line_starts(self):
        self.assertEqual(self.db.index, {"city": 66, "name": 34})

    def test_8_get_jumps_straight_to_the_line(self):
        # Spoil the first line. A get that reads every line will crash on it.
        with open(self.path, "r+b") as f:
            f.write(b"x" * 33)
        self.assertEqual(self.db.get("name"), "Ada")
        self.assertEqual(self.db.get("city"), "Rome")
        self.assertIsNone(self.db.get("country"))

    def test_9_index_is_rebuilt_after_a_restart(self):
        reopened = LogKV(self.path)
        self.assertEqual(reopened.index, {"city": 66, "name": 34})
        self.assertEqual(reopened.get("city"), "Rome")


if __name__ == "__main__":
    unittest.main()
