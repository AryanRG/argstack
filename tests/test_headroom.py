import importlib.util
from pathlib import Path
import unittest

reader = Path(__file__).resolve().parents[1] / "skills/fleet-routing/scripts/headroom.py"
spec = importlib.util.spec_from_file_location("quota_reader", reader)
quota = importlib.util.module_from_spec(spec)
spec.loader.exec_module(quota)


class HeadroomTests(unittest.TestCase):
    def setUp(self):
        self.sample = dict(label="Claude weekly", checked=1000, deadline=1300,
                           overall="42% left", session="5h 11%", sessionDeadline=1050,
                           resets="1 available", resetDeadline=1100)

    def test_deadlines(self):
        def read(at):
            return quota.render([self.sample], at)
        self.assertIn("42% left | 5h 11% | 1 available | 49s old", read(1049))
        self.assertIn("42% left | 5h unknown | 1 available", read(1050))
        self.assertIn("42% left | 5h unknown | resets unknown", read(1100))
        self.assertNotIn("%", read(1300))
        self.assertNotIn("%", read(999))

    def test_missing_corrupt_and_duplicate(self):
        for rows in ([], [None], [{}], [self.sample, self.sample],
                     [dict(self.sample, checked="yesterday")],
                     [dict(self.sample, session="a\nb")]):
            self.assertEqual(quota.render(rows, 1002).count(" unknown"), 4)

    def test_separate_provider_ages(self):
        old = dict(self.sample, deadline=2000)
        rows = [old, dict(old, label="Gemini weekly")]
        text = quota.render(rows, 1320)
        self.assertIn("Claude weekly unknown", text)
        self.assertIn("Gemini weekly 42% left", text)

    def test_instructions(self):
        for skill in ("fleet-routing", "fleet-shadow"):
            text = (reader.parents[2] / skill / "SKILL.md").read_text()
            self.assertIn("quota-headroom", text)
        self.assertIn("Never spend a reset", (reader.parents[2] / "fleet-shadow/SKILL.md").read_text())
