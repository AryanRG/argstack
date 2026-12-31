#!/usr/bin/env python3
"""Generate engine-specific palette files from diagramming/references/palette.json.

Usage:
    python3 sync_palette.py          # write generated files
    python3 sync_palette.py --check  # exit 1 if generated files are out of date
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
SKILLS_DIR = SKILL_ROOT.parent
CANONICAL = SKILL_ROOT / "references" / "palette.json"
D2_OUT = SKILLS_DIR / "d2-diagrams" / "references" / "theme-classes.d2"
EXCALIDRAW_OUT = SKILLS_DIR / "excalidraw-diagrams" / "references" / "palette.json"


def generate_d2_classes(palette: dict) -> str:
    typo = palette["typography"]
    node_fs = typo["nodeSize"]
    edge_fs = typo["edgeSize"]
    ev_fs = typo["evidenceSize"]

    lines = [
        "# Auto-generated from skills/diagramming/references/palette.json",
        "# Do not edit by hand; run skills/diagramming/scripts/sync_palette.py",
        "",
        "classes: {",
    ]

    for name, spec in palette["roles"].items():
        lines.append(f"  {name}: {{")
        if spec.get("shape"):
            lines.append(f"    shape: {spec['shape']}")
        lines.append("    style: {")
        lines.append(f"      fill: \"{spec['fill']}\"")
        lines.append(f"      stroke: \"{spec['stroke']}\"")
        lines.append(f"      font-color: \"{spec['text']}\"")
        lines.append(f"      stroke-width: {spec['strokeWidth']}")
        lines.append("      bold: false")
        fs = spec.get("fontSize", ev_fs if spec.get("monospace") else node_fs)
        lines.append(f"      font-size: {fs}")
        if spec.get("dashed"):
            lines.append("      stroke-dash: 5")
        if spec.get("borderRadius") is not None:
            lines.append(f"      border-radius: {spec['borderRadius']}")
        if spec.get("monospace"):
            lines.append("      font: mono")
        lines.append("    }")
        lines.append("  }")

    for name, spec in palette["statusOverlays"].items():
        lines.append(f"  {name}: {{")
        lines.append("    style: {")
        lines.append(f"      stroke: \"{spec['stroke']}\"")
        lines.append(f"      stroke-width: {spec['strokeWidth']}")
        lines.append("    }")
        lines.append("  }")

    for name, spec in palette["edges"].items():
        cls = "edge_default" if name == "default" else f"edge_{name}"
        lines.append(f"  {cls}: {{")
        lines.append("    style: {")
        lines.append(f"      stroke: \"{spec['stroke']}\"")
        lines.append(f"      stroke-width: {spec['strokeWidth']}")
        lines.append(f"      font-color: \"{spec.get('fontColor', palette['canvas']['mutedInk'])}\"")
        lines.append(f"      font-size: {edge_fs}")
        lines.append("      bold: false")
        if spec.get("dashed"):
            lines.append("      stroke-dash: 5")
        lines.append("    }")
        lines.append("  }")

    lines.append("}")
    lines.append("")
    return "\n".join(lines)


def generate_excalidraw_palette(palette: dict) -> str:
    derived = {
        "_generatedFrom": "skills/diagramming/references/palette.json",
        "_doNotEditByHand": "Run skills/diagramming/scripts/sync_palette.py",
        **palette,
    }
    return json.dumps(derived, indent=2) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Fail if derived files differ")
    args = parser.parse_args()

    palette = json.loads(CANONICAL.read_text(encoding="utf-8"))
    targets = [
        (D2_OUT, generate_d2_classes(palette)),
        (EXCALIDRAW_OUT, generate_excalidraw_palette(palette)),
    ]

    if args.check:
        drifted = []
        for path, expected in targets:
            if not path.exists() or path.read_text(encoding="utf-8") != expected:
                drifted.append(str(path))
        if drifted:
            print("Palette drift detected in:", file=sys.stderr)
            for item in drifted:
                print(f"  - {item}", file=sys.stderr)
            print("Run: python3 skills/diagramming/scripts/sync_palette.py", file=sys.stderr)
            return 1
        print("OK: all derived palette files match canonical palette.json")
        return 0

    for path, content in targets:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        print(f"Wrote {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
