import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"


class CollectionTest(unittest.TestCase):
    def test_bundled_install_and_dependencies(self):
        bundles = {
            "coordinator": {"coordinator", "fleet-routing", "fleet-shadow"},
            "fleet-shadow": {"fleet-routing", "fleet-shadow"},
            "council": {"council", "fleet-routing"},
            "": {p.parent.name for p in SKILLS.glob("*/SKILL.md")},
        }
        for name, expected in bundles.items():
            with self.subTest(skill=name), tempfile.TemporaryDirectory() as folder:
                target = Path(folder) / "skills"
                cmd = [sys.executable, str(ROOT / "install.py"), "--target", str(target)]
                if name:
                    cmd.append(name)
                subprocess.run(cmd, check=True, capture_output=True)
                self.assertEqual({p.name for p in target.iterdir()}, expected)
                for p in target.iterdir():
                    self.assertTrue(p.is_symlink() and (p / "SKILL.md").is_file())
                    self.assertTrue(p.samefile(SKILLS / p.name))

    def test_dispatch_rules(self):
        def read(name):
            return (SKILLS / name / "SKILL.md").read_text()
        policy = read("fleet-routing")
        self.assertIn("Astra@CX", policy)
        self.assertIn("Opus 5.6", policy)
        self.assertIn("normal speed", policy)
        self.assertIn("Fable 5.2", policy)
        self.assertIn("xhigh", policy)
        for name in ("coordinator", "fleet-shadow", "council"):
            self.assertIn("../fleet-routing/SKILL.md", read(name))
            self.assertNotIn("27 Dec", read(name))
        for normal, elevated in [("Sonnet 5.6@CL", "Opus 5.6@CL"),
                                 ("Helium@AGY", "Neon@AGY"),
                                 ("Sol 6.2@CX", "Astra@CX")]:
            self.assertIn(f"| {normal} | {elevated}", policy)
        self.assertIn("thought_level=xhigh", policy)
        self.assertIn("serviceTier=default", policy)
        self.assertNotIn("kiro", policy.lower())
        self.assertIn("Default to three seats", read("council"))
        self.assertNotIn("kiro_proxy", read("council"))
        for text in (policy, read("council")):
            self.assertIn("pi_anthropic_api", text)
            self.assertIn("claude-api-credits/api-credits/fable-5-2", text)
            self.assertNotIn("Fable@K", text)
        self.assertNotIn('mode: "queue"', read("fleet-shadow"))

    def test_fleet_handoff(self):
        policy = (SKILLS / "fleet-routing/SKILL.md").read_text()
        shadow = (SKILLS / "fleet-shadow/SKILL.md").read_text()
        self.assertIn("Astra@CX", next(l for l in policy.splitlines() if l.startswith("Lane leads")))
        self.assertIn("For customer-facing writing use **Astra@CX**", policy)
        self.assertIn("Risk takes priority over quota", policy)
        self.assertIn("same independent reviewer", policy)
        self.assertIn("fresh cross-family reviewer on the exact final head", policy)
        self.assertIn("owning coordinator first", policy)
        self.assertIn("Withdraw READY", policy)
        self.assertIn("no fixed lane or child count", shadow)
        self.assertIn("READY by SHA", shadow)

    def test_comment_audit_is_opt_in(self):
        root = SKILLS / "no-comments"
        text = (root / "SKILL.md").read_text()
        self.assertIn("disable-model-invocation: true", text.split("---")[1])
        self.assertIn("allow_implicit_invocation: false", (root / "agents/openai.yaml").read_text())
        self.assertTrue((root / "references/comment-sicko.md").is_file())
        self.assertIn("read-only audit", text)

    def test_demo_assets_and_scripts(self):
        root = SKILLS / "app-demo-video"
        self.assertTrue(json.loads((root / "assets/motion/cues.json").read_text()))
        self.assertTrue((root / "assets/motion/index.jsx").is_file())
        for path in (root / "scripts").glob("*.py"):
            compile(path.read_text(), str(path), "exec")
        subprocess.run(["node", "--check", str(root / "scripts/hq_recorder.cjs")], check=True)
