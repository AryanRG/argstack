import json
from pathlib import Path
import runpy
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
BRIEF = ROOT / "skills/fleet-shadow/scripts/brief.py"
publish = runpy.run_path(str(BRIEF))["publish"]
BODY = """Now: Owners assigned
Next: Verify the result
Needs you: None
Evidence: Read the receipt
- Lane · pending 🔎"""


class FleetBriefTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.root = self.base / "catalog"
        self.folder = self.root / "one"
        self.folder.mkdir(parents=True)
        self.route = self.folder / "route.json"
        self.route.write_text(
            json.dumps(dict(environmentId="local", projectId="one", shadowId="t:owner"))
        )
        self.status = self.folder / "STATUS.md"

    def put(self, body=BODY):
        return publish(self.root, "local", "one", "t:owner", body)

    def test_private_idempotent_publication(self):
        self.assertTrue(self.put())
        initial = self.status.stat()
        self.assertEqual(initial.st_mode & 0o777, 0o600)
        self.assertFalse(self.put(BODY.replace("\n", "\r\n")))
        self.assertEqual(initial.st_ino, self.status.stat().st_ino)
        self.assertTrue(self.put(BODY.replace("pending", "finished")))
        self.assertIn("finished", self.status.read_text())
        self.assertEqual(
            {p.name for p in self.folder.iterdir()}, {"route.json", "STATUS.md"}
        )

    def test_wrong_context_does_not_write(self):
        self.put()
        for key in ("environmentId", "projectId", "shadowId"):
            route = dict(environmentId="local", projectId="one", shadowId="t:owner")
            route[key] = "other"
            self.route.write_text(json.dumps(route))
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.put(BODY + " wrong")
        with self.assertRaises(ValueError):
            publish(self.root, "local", "../one", "t:owner", BODY)
        self.assertEqual(self.status.read_text(), BODY + "\n")

    def test_bad_input_preserves_previous_snapshot(self):
        self.put()
        for value in (
            "",
            BODY.replace("Next:", "Then:"),
            BODY.replace("None", " "),
            BODY + "\0",
            BODY + "💡" * 5000,
            BODY + " " * 20000,
        ):
            with self.assertRaises(ValueError):
                self.put(value)
        self.assertEqual(self.status.read_text(), BODY + "\n")

    def test_reject_links(self):
        other = self.base / "elsewhere"
        other.write_text("kept")
        self.status.symlink_to(other)
        with self.assertRaises(ValueError):
            self.put()
        self.status.unlink()
        alias = self.base / "alias"
        alias.symlink_to(self.root, target_is_directory=True)
        with self.assertRaises(ValueError):
            publish(alias, "local", "one", "t:owner", BODY)
        self.route.unlink()
        self.route.symlink_to(other)
        with self.assertRaises(ValueError):
            self.put()
        self.assertEqual(other.read_text(), "kept")
