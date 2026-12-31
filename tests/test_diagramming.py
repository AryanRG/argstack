import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
DIAGRAM_SKILLS = ("diagramming", "d2-diagrams", "excalidraw-diagrams")
ALLOWED_FM_KEYS = {"name", "description", "license", "metadata"}
FORBIDDEN_TOKENS = ("${CLAUDE_SKILL_DIR}", "$ARGUMENTS", "$1", "!`")


def parse_frontmatter(text: str) -> dict[str, str]:
    m = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    if not m:
        raise AssertionError("Missing YAML frontmatter")
    fm: dict[str, str] = {}
    for line in m.group(1).splitlines():
        if not line.strip():
            continue
        k, sep, v = line.partition(":")
        if not sep:
            raise AssertionError(f"Invalid frontmatter line: {line}")
        fm[k.strip()] = v.strip()
    return fm


class DiagrammingSkillTests(unittest.TestCase):
    def test_frontmatter_and_portability(self):
        for name in DIAGRAM_SKILLS:
            skill_md = SKILLS / name / "SKILL.md"
            self.assertTrue(skill_md.is_file(), f"Missing {skill_md}")
            text = skill_md.read_text(encoding="utf-8")
            fm = parse_frontmatter(text)
            self.assertTrue(set(fm.keys()).issubset(ALLOWED_FM_KEYS), f"{name} has unsafe frontmatter keys: {fm.keys()}")
            self.assertEqual(fm.get("name"), name)
            desc = fm.get("description", "")
            self.assertTrue(desc.startswith('"') and desc.endswith('"'), f"{name} description must be quoted")
            unquoted = desc[1:-1]
            self.assertGreater(len(unquoted), 20)
            self.assertLess(len(unquoted), 1024)
            self.assertNotIn("<", unquoted)
            self.assertNotIn(">", unquoted)
            for tok in FORBIDDEN_TOKENS:
                self.assertNotIn(tok, text, f"{name}/SKILL.md contains non-portable token {tok}")

    def test_palette_parity(self):
        sync = SKILLS / "diagramming/scripts/sync_palette.py"
        res = subprocess.run([sys.executable, str(sync), "--check"], capture_output=True, text=True)
        self.assertEqual(res.returncode, 0, msg=res.stderr or res.stdout)

    def test_sibling_and_reference_links(self):
        expected = [
            SKILLS / "diagramming/references/palette.json",
            SKILLS / "diagramming/references/design-system.md",
            SKILLS / "diagramming/scripts/sync_palette.py",
            SKILLS / "d2-diagrams/references/d2-reference.md",
            SKILLS / "d2-diagrams/references/theme-classes.d2",
            SKILLS / "d2-diagrams/scripts/setup.sh",
            SKILLS / "d2-diagrams/scripts/render.py",
            SKILLS / "excalidraw-diagrams/references/palette.json",
            SKILLS / "excalidraw-diagrams/references/skeleton-guide.md",
            SKILLS / "excalidraw-diagrams/runtime/package.json",
            SKILLS / "excalidraw-diagrams/runtime/package-lock.json",
            SKILLS / "excalidraw-diagrams/scripts/setup.sh",
            SKILLS / "excalidraw-diagrams/scripts/validate_excalidraw.mjs",
            SKILLS / "excalidraw-diagrams/scripts/render_excalidraw.mjs",
        ]
        for p in expected:
            self.assertTrue(p.is_file(), f"Missing expected skill file: {p}")

    def test_installer_expands_diagramming_bundle(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "skills"
            cmd = [sys.executable, str(ROOT / "install.py"), "--target", str(target), "diagramming"]
            subprocess.run(cmd, check=True, capture_output=True)
            for name in DIAGRAM_SKILLS:
                self.assertTrue((target / name / "SKILL.md").samefile(SKILLS / name / "SKILL.md"))

        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "skills"
            cmd = [sys.executable, str(ROOT / "install.py"), "--target", str(target), "d2-diagrams"]
            subprocess.run(cmd, check=True, capture_output=True)
            self.assertTrue((target / "d2-diagrams" / "SKILL.md").samefile(SKILLS / "d2-diagrams/SKILL.md"))
            self.assertFalse(os.path.lexists(target / "diagramming"))

    def test_d2_class_lint_forms_and_remote_icon_guards(self):
        render = SKILLS / "d2-diagrams/scripts/render.py"
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)

            # 1. Valid dotted class syntax, quoted label with "class:", spread import, bare @import, quoted class with space, and link:
            (t / "sub dir").mkdir()
            (t / "sub dir" / "extra.d2").write_text("ext_cls: { style.fill: \"#eff6ff\" }\n", encoding="utf-8")
            (t / "bare.d2").write_text("bare_cls: { style.fill: \"#f0fdf4\" }\n", encoding="utf-8")
            valid = t / "valid.d2"
            valid.write_text(
                'classes.svc.style.fill: "#eff6ff"\n'
                'classes: {\n'
                '  box.style.stroke: "#2563eb"\n'
                '  "my class": { style.fill: "#f5f3ff" }\n'
                '  ...@"sub dir/extra.d2"\n'
                '}\n'
                'a: "Ticket class: VIP" { class: svc; link: https://example.com/docs }\n'
                'b: "Box" { class: [box; ext_cls; "my class"] }\n'
                'a -> b\n',
                encoding="utf-8",
            )
            r_ok = subprocess.run([sys.executable, str(render), "--no-png", "--no-remote-assets", str(valid)], capture_output=True, text=True)
            self.assertEqual(r_ok.returncode, 0, msg=r_ok.stderr)
            self.assertTrue((t / "valid.svg").is_file())

            bare_src = t / "bare_user.d2"
            bare_src.write_text('classes: @bare\na: "Node" { class: bare_cls }\n', encoding="utf-8")
            r_bare = subprocess.run([sys.executable, str(render), "--no-png", str(bare_src)], capture_output=True, text=True)
            self.assertEqual(r_bare.returncode, 0, msg=r_bare.stderr)

            # 2. Quoted undefined class typo must fail loudly
            bad_quoted = t / "bad_quoted.d2"
            bad_quoted.write_text('a: "Node" { class: "nosuch" }\n', encoding="utf-8")
            r_bad = subprocess.run([sys.executable, str(render), "--no-png", str(bad_quoted)], capture_output=True, text=True)
            self.assertNotEqual(r_bad.returncode, 0)
            self.assertIn("nosuch", r_bad.stderr)

            # 3. Remote icon via vars substitution blocked by --no-remote-assets
            remote_var = t / "remote_var.d2"
            remote_var.write_text(
                'vars: { u: "https://remote.example/icon.svg" }\n'
                'a: "Srv" { icon: ${u} }\n',
                encoding="utf-8",
            )
            r_rem = subprocess.run([sys.executable, str(render), "--no-png", "--no-remote-assets", str(remote_var)], capture_output=True, text=True)
            self.assertNotEqual(r_rem.returncode, 0)
            self.assertIn("remote.example", r_rem.stderr)

            # 4. --untrusted disables local imports even during d2 validate (must not read secret.d2!)
            (t / "secret.d2").write_text("invalid {{{ syntax\n", encoding="utf-8")
            untrusted = t / "untrusted.d2"
            untrusted.write_text('...@secret\na -> b\n', encoding="utf-8")
            r_unt = subprocess.run([sys.executable, str(render), "--no-png", "--untrusted", str(untrusted)], capture_output=True, text=True)
            self.assertNotEqual(r_unt.returncode, 0)
            self.assertIn("local-file access is disabled", r_unt.stderr)
            self.assertNotIn("invalid {{{ syntax", r_unt.stderr)

            # 5. Import graph cap (200) is enforced unconditionally even with zero classes (flat fan-out, depth 1)
            fan_dir = t / "fan"
            fan_dir.mkdir()
            imports = []
            for idx in range(201):
                (fan_dir / f"p{idx}.d2").write_text(f"n{idx}\n", encoding="utf-8")
                imports.append(f"...@p{idx}")
            (fan_dir / "root.d2").write_text("\n".join(imports) + "\n", encoding="utf-8")
            r_cap = subprocess.run([sys.executable, str(render), "--no-png", str(fan_dir / "root.d2")], capture_output=True, text=True)
            self.assertNotEqual(r_cap.returncode, 0)
            self.assertIn("exceeds", r_cap.stderr)

    def test_d2_multiboard_refuses_unmanaged_directory(self):
        render = SKILLS / "d2-diagrams/scripts/render.py"
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            # Create an unrelated user directory `docs/notes.txt`
            user_dir = t / "docs"
            user_dir.mkdir()
            notes = user_dir / "notes.txt"
            notes.write_text("do not delete me", encoding="utf-8")

            src = t / "docs.d2"
            src.write_text("a -> b\nlayers: {\n  detail: { b -> c }\n}\n", encoding="utf-8")

            # Must refuse to overwrite unmanaged docs/ directory and preserve notes.txt
            r_refuse = subprocess.run([sys.executable, str(render), "--no-png", str(src)], capture_output=True, text=True)
            self.assertNotEqual(r_refuse.returncode, 0)
            self.assertTrue(notes.is_file())
            self.assertEqual(notes.read_text(encoding="utf-8"), "do not delete me")

            # Rendering into a fresh target succeeds and marks it managed; repeat render also succeeds
            out = t / "boards.svg"
            r_ok1 = subprocess.run([sys.executable, str(render), "--no-png", str(src), str(out)], capture_output=True, text=True)
            self.assertEqual(r_ok1.returncode, 0, msg=r_ok1.stderr)
            self.assertTrue((t / "boards" / ".d2-diagrams-managed").is_file())
            r_ok2 = subprocess.run([sys.executable, str(render), "--no-png", str(src), str(out)], capture_output=True, text=True)
            self.assertEqual(r_ok2.returncode, 0, msg=r_ok2.stderr)

    def test_excalidraw_validator_rules(self):
        validator = SKILLS / "excalidraw-diagrams/scripts/validate_excalidraw.mjs"
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            # Broken arrow target fails
            bad = t / "bad.skeleton.json"
            bad.write_text(json.dumps({
                "mode": "skeleton",
                "skeleton": [
                    {"id": "a", "type": "rectangle", "x": 0, "y": 0, "width": 100, "height": 50},
                    {"id": "arr", "type": "arrow", "x": 100, "y": 25, "start": {"id": "a"}, "end": {"id": "missing_node"}},
                ],
            }), encoding="utf-8")
            r_bad = subprocess.run(["node", str(validator), str(bad)], capture_output=True, text=True)
            self.assertNotEqual(r_bad.returncode, 0)
            self.assertIn("missing_node", r_bad.stderr)

            # Stale boundElements entry on a hand-edited scene warns but does not fail
            stale = t / "stale.excalidraw"
            stale.write_text(json.dumps({
                "type": "excalidraw",
                "version": 2,
                "elements": [
                    {"id": "a", "type": "rectangle", "x": 0, "y": 0, "width": 120, "height": 60, "boundElements": [{"id": "deleted_arrow", "type": "arrow"}]},
                ],
                "appState": {"viewBackgroundColor": "#ffffff"},
                "files": {},
            }), encoding="utf-8")
            r_stale = subprocess.run(["node", str(validator), str(stale)], capture_output=True, text=True)
            self.assertEqual(r_stale.returncode, 0, msg=r_stale.stderr)
            self.assertIn("stale reference", r_stale.stderr)

    def test_excalidraw_offline_render_urls_xml_editability_and_limits(self):
        setup = SKILLS / "excalidraw-diagrams/scripts/setup.sh"
        check = subprocess.run(["bash", str(setup), "--check-only"], capture_output=True, text=True)
        if check.returncode != 0:
            self.skipTest("Excalidraw offline runtime not set up on this host")

        renderer = SKILLS / "excalidraw-diagrams/scripts/render_excalidraw.mjs"
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            # 1. Text URL, hyperlink, and NBSP must succeed and yield valid XML SVG
            skel = t / "urls.excalidraw.skeleton.json"
            skel.write_text(json.dumps({
                "mode": "skeleton",
                "skeleton": [
                    {
                        "id": "api", "type": "rectangle", "x": 40, "y": 40, "width": 280, "height": 80,
                        "backgroundColor": "#eff6ff", "strokeColor": "#2563eb", "roughness": 1,
                        "link": "https://acme.example/docs",
                        "label": {"text": "POST\u00a0https://api.acme.example/v1", "fontSize": 15, "fontFamily": 5, "strokeColor": "#1e293b"},
                    },
                    {
                        "id": "db", "type": "rectangle", "x": 420, "y": 40, "width": 180, "height": 80,
                        "backgroundColor": "#f0fdfa", "strokeColor": "#0f766e", "roughness": 1,
                        "label": {"text": "Postgres", "fontSize": 16, "fontFamily": 5, "strokeColor": "#1e293b"},
                    },
                    {
                        "id": "arr1", "type": "arrow", "x": 320, "y": 80, "points": [[0, 0], [100, 0]],
                        "strokeColor": "#64748b", "roughness": 1, "start": {"id": "api"}, "end": {"id": "db"},
                    },
                ],
            }), encoding="utf-8")
            r_ok = subprocess.run(["node", str(renderer), str(skel), "--verify-editable"], capture_output=True, text=True)
            self.assertEqual(r_ok.returncode, 0, msg=r_ok.stderr)
            svg_path = t / "urls.svg"
            self.assertTrue(svg_path.is_file())
            self.assertTrue((t / "urls.png").is_file())
            # Must parse strictly as valid XML (fails if &nbsp; leaked!)
            ET.fromstring(svg_path.read_text(encoding="utf-8"))

            # 2. Loose unbound arrow in a scene must fail --verify-editable
            scene = json.loads((t / "urls.excalidraw").read_text(encoding="utf-8"))
            for el in scene["elements"]:
                if el["type"] == "arrow":
                    el["startBinding"] = None
                    el["endBinding"] = None
            loose = t / "loose.excalidraw"
            loose.write_text(json.dumps(scene), encoding="utf-8")
            r_loose = subprocess.run(["node", str(renderer), str(loose), "--verify-editable"], capture_output=True, text=True)
            self.assertNotEqual(r_loose.returncode, 0)
            self.assertIn("unbound", r_loose.stderr)

            # 2b. Unbound arrow in skeleton mode must fail --verify-editable cleanly WITHOUT writing scene/tmp files
            unbound_skel = t / "unbound.excalidraw.skeleton.json"
            unbound_skel.write_text(json.dumps({
                "mode": "skeleton",
                "skeleton": [
                    {"id": "a", "type": "rectangle", "x": 40, "y": 40, "width": 120, "height": 60},
                    {"id": "free_arr", "type": "arrow", "x": 200, "y": 70, "points": [[0, 0], [100, 0]]},
                ],
            }), encoding="utf-8")
            r_unb = subprocess.run(["node", str(renderer), str(unbound_skel), "--verify-editable"], capture_output=True, text=True)
            self.assertNotEqual(r_unb.returncode, 0)
            self.assertIn("unbound", r_unb.stderr)
            self.assertFalse((t / "unbound.excalidraw").exists())
            self.assertEqual([p.name for p in t.glob(".unbound*.tmp.*")], [])

            # 3. Raster limits enforced strictly (must not silently exceed maxDim / maxPixels)
            r_cap = subprocess.run(
                ["node", str(renderer), str(skel), "--max-dim", "50", "--max-pixels", "2500"],
                capture_output=True, text=True,
            )
            self.assertNotEqual(r_cap.returncode, 0)
            self.assertIn("exceeds raster limits", r_cap.stderr)


if __name__ == "__main__":
    unittest.main()
