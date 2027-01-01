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

    def test_aggregate_does_not_enable_other_routes(self):
        gem = dict(self.sample, label="Gemini weekly", overall="71% left")
        agy = dict(self.sample, label="AGY Claude + GPT weekly", overall="0% left",
                   session="5h inactive (weekly exhausted)", deadline=1080)
        text = quota.render([self.sample, gem, agy], 1010)
        self.assertIn("Gemini weekly 71% left", text)
        self.assertIn("Claude weekly 42% left", text)
        self.assertIn("AGY Claude + GPT weekly 0% left | 5h inactive", text)
        self.assertIn("AGY Claude + GPT weekly unknown", quota.render([gem], 1010))
        self.assertIn("AGY Claude + GPT weekly unknown", quota.render([gem, agy], 1080))
        renewed = dict(agy, overall="95% left", session="5h 45%", deadline=1400,
                       sessionDeadline=1200)
        self.assertIn("AGY Claude + GPT weekly 95% left | 5h 45%", quota.render([renewed], 1100))

    def test_retired_provider_is_ignored_in_older_snapshots(self):
        old = dict(self.sample, label="Kiro monthly")
        result = quota.render([old, self.sample], 1010)
        self.assertNotIn("Kiro", result)
        self.assertEqual(len(result.splitlines()), 4)
        self.assertIn("Claude weekly 42% left", result)

    def test_instructions(self):
        for skill in ("fleet-routing", "fleet-shadow"):
            text = (reader.parents[2] / skill / "SKILL.md").read_text()
            self.assertIn("quota-headroom", text)
        self.assertIn("Never spend a reset", (reader.parents[2] / "fleet-shadow/SKILL.md").read_text())
