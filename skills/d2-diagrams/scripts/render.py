#!/usr/bin/env python3
"""Render a .d2 diagram to SVG and native 2x PNG using the local d2 CLI.

Features:
- Defaults to --layout=tala (open source and built-in since D2 v0.9.0)
- Runs `d2 validate` and inspects compiled D2 JSON (`--stdout-format=json`)
  for compiler-accurate class-reference linting and remote `icon:` detection
  (handles vars, quoted imports, nested layers/scenarios/steps; ignores `link:`)
- `--untrusted` disables local file reads (`--allow-local-files=false`) and
  enables `--no-remote-assets`
- Same-filesystem atomic temp staging for both SVG and PNG before replacing
  prior outputs; refuses to overwrite any non-empty multi-board directory
  without a `.d2-diagrams-managed` ownership marker

Usage:
    python3 render.py input.d2 [output.svg] [options]
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
THEME_CLASSES_PATH = SCRIPT_DIR.parent / "references" / "theme-classes.d2"
MANAGED_MARKER = ".d2-diagrams-managed"
MAX_IMPORT_FILES = 200

# Matches @path, @"quoted path", @'quoted path', ...@path, ...@"quoted path"
IMPORT_RE = re.compile(r"""(?:\.\.\.)?@(?:"([^"]+)"|'([^']+)'|([A-Za-z0-9_./-]+))""")


def check_d2() -> tuple[str, tuple[int, int, int]]:
    d2_bin = shutil.which("d2")
    if not d2_bin:
        print(
            "ERROR: `d2` CLI not found on PATH.\n"
            "Install it first:\n"
            "  macOS: brew install d2\n"
            "  Linux/macOS: curl -fsSL https://d2lang.com/install.sh | sh -s --",
            file=sys.stderr,
        )
        raise SystemExit(3)
    res = subprocess.run([d2_bin, "--version"], capture_output=True, text=True, check=False)
    ver_str = (res.stdout or res.stderr).strip()
    m = re.search(r"v?(\d+)\.(\d+)\.(\d+)", ver_str)
    ver = tuple(int(g) for g in m.groups()) if m else (0, 0, 0)
    return d2_bin, ver


def strip_comments(text: str) -> str:
    """Strip `#` line comments outside quotes (best-effort)."""
    out_lines = []
    for line in text.splitlines():
        in_sq = False
        in_dq = False
        buf = []
        i = 0
        while i < len(line):
            ch = line[i]
            if ch == "\\" and (in_sq or in_dq) and i + 1 < len(line):
                buf.append(line[i : i + 2])
                i += 2
                continue
            if ch == "'" and not in_dq:
                in_sq = not in_sq
            elif ch == '"' and not in_sq:
                in_dq = not in_dq
            elif ch == "#" and not in_sq and not in_dq:
                break
            buf.append(ch)
            i += 1
        out_lines.append("".join(buf))
    return "\n".join(out_lines)


def resolve_import_path(base_dir: Path, raw_ref: str) -> Path | None:
    for cand in (base_dir / raw_ref, base_dir / f"{raw_ref}.d2"):
        if cand.is_file():
            return cand.resolve()
    return None


def collect_source_files(entry: Path) -> list[Path]:
    """Walk entry .d2 and all local @imports (fails closed if graph exceeds cap)."""
    found: list[Path] = []
    seen: set[Path] = set()
    queue = [entry.resolve()]
    while queue:
        cur = queue.pop(0)
        if cur in seen or not cur.is_file():
            continue
        if len(found) >= MAX_IMPORT_FILES:
            print(
                f"ERROR: import graph exceeds {MAX_IMPORT_FILES} files; refusing incomplete inspection.",
                file=sys.stderr,
            )
            raise SystemExit(1)
        seen.add(cur)
        found.append(cur)
        text = strip_comments(cur.read_text(encoding="utf-8", errors="replace"))
        for m in IMPORT_RE.finditer(text):
            ref = m.group(1) or m.group(2) or m.group(3)
            if not ref:
                continue
            target = resolve_import_path(cur.parent, ref)
            if target:
                queue.append(target)
    return found


def extract_top_level_keys(text: str) -> set[str]:
    """Extract top-level map keys from a D2 file (used for spread-imported class files)."""
    cleaned = strip_comments(text)
    keys: set[str] = set()
    depth = 0
    buf: list[str] = []
    for ch in cleaned:
        if ch == "{":
            if depth == 0:
                stmt = "".join(buf).strip()
                m = re.match(r'^["\']?([A-Za-z0-9_-]+)["\']?(?:\.[A-Za-z0-9_.-]+)?\s*:', stmt)
                if m:
                    keys.add(m.group(1))
                buf = []
            depth += 1
        elif ch == "}":
            depth = max(0, depth - 1)
            if depth == 0:
                buf = []
        elif depth == 0:
            if ch in "\n;":
                stmt = "".join(buf).strip()
                m = re.match(r'^["\']?([A-Za-z0-9_-]+)["\']?(?:\.[A-Za-z0-9_.-]+)?\s*:', stmt)
                if m:
                    keys.add(m.group(1))
                buf = []
            else:
                buf.append(ch)
    return keys


def extract_defined_classes(files: list[Path]) -> tuple[set[str], bool]:
    """Extract declared class names across all D2 syntax forms.

    Handles:
      - `classes: { svc: { ... } }`
      - `classes: { svc.style.fill: red }`
      - `classes.svc.style.fill: red` / `classes.svc: { ... }`
      - `classes: { ...@theme }` (resolves spread file's top-level keys)
    Returns (defined_names, incomplete_flag).
    """
    defined: set[str] = set()
    incomplete = False
    for f in files:
        cleaned = strip_comments(f.read_text(encoding="utf-8", errors="replace"))

        # Form A: dotted root declarations: `classes.foo... : ...` or `classes."my class"...`
        for m in re.finditer(r'(?:^|[;\n])\s*classes\.(?:"([^"]+)"|\'([^\']+)\'|([A-Za-z0-9_-]+))', cleaned):
            defined.add(m.group(1) or m.group(2) or m.group(3))

        # Form A2: direct file import `classes: @bare` or `classes: @"sub/bare"`
        for m in re.finditer(r'\bclasses\s*:\s*@(?:"([^"]+)"|\'([^\']+)\'|([A-Za-z0-9_./-]+))', cleaned):
            ref = m.group(1) or m.group(2) or m.group(3)
            imp = resolve_import_path(f.parent, ref) if ref else None
            if imp:
                defined.update(extract_top_level_keys(imp.read_text(encoding="utf-8", errors="replace")))
            else:
                incomplete = True

        # Form B: block declarations `classes: { ... }`
        pos = 0
        while True:
            m = re.search(r"\bclasses\s*:\s*\{", cleaned[pos:])
            if not m:
                break
            start = pos + m.end()
            depth = 1
            i = start
            stmt_buf: list[str] = []

            def flush_stmt(raw: str) -> None:
                nonlocal incomplete
                s = raw.strip()
                if not s:
                    return
                sm = re.match(r'^\.\.\.@(?:"([^"]+)"|\'([^\']+)\'|([A-Za-z0-9_./-]+))', s)
                if sm:
                    ref = sm.group(1) or sm.group(2) or sm.group(3)
                    imp = resolve_import_path(f.parent, ref) if ref else None
                    if imp:
                        defined.update(extract_top_level_keys(imp.read_text(encoding="utf-8", errors="replace")))
                    else:
                        incomplete = True
                    return
                km = re.match(r'^(?:"([^"]+)"|\'([^\']+)\'|([A-Za-z0-9_-]+))(?:\.[A-Za-z0-9_.-]+)?\s*:', s)
                if km:
                    defined.add(km.group(1) or km.group(2) or km.group(3))

            while i < len(cleaned) and depth > 0:
                ch = cleaned[i]
                if ch == "{":
                    if depth == 1:
                        flush_stmt("".join(stmt_buf))
                        stmt_buf = []
                    depth += 1
                elif ch == "}":
                    if depth == 1:
                        flush_stmt("".join(stmt_buf))
                        stmt_buf = []
                    depth -= 1
                elif depth == 1:
                    if ch in "\n;":
                        flush_stmt("".join(stmt_buf))
                        stmt_buf = []
                    else:
                        stmt_buf.append(ch)
                i += 1
            pos = i
    return defined, incomplete


def inspect_compiled_graph(d2_bin: str, src: Path, allow_local_files: bool) -> dict:
    """Compile to D2 JSON without fetching remote assets to inspect resolved icons & classes."""
    cmd = [d2_bin, "--bundle=false", "--stdout-format=json"]
    if not allow_local_files:
        cmd.append("--allow-local-files=false")
    cmd.extend([str(src), "-"])
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if res.returncode != 0:
        msg = (res.stderr or res.stdout).strip()
        print(f"ERROR: d2 JSON compile failed:\n{msg}", file=sys.stderr)
        raise SystemExit(1)
    try:
        return json.loads(res.stdout)
    except json.JSONDecodeError as exc:
        print(f"ERROR: failed to parse d2 JSON AST: {exc}", file=sys.stderr)
        raise SystemExit(1)


def walk_graph_metadata(board: dict, used_classes: set[str], remote_hosts: set[str]) -> None:
    """Recursively gather applied `classes` and remote `icon` hosts across all boards."""
    def check_item(item: dict | None) -> None:
        if not isinstance(item, dict):
            return
        for cls in item.get("classes") or ():
            if isinstance(cls, str) and cls:
                used_classes.add(cls)
        icon = item.get("icon")
        if isinstance(icon, dict):
            scheme = (icon.get("Scheme") or "").lower()
            host = icon.get("Host") or ""
            if scheme in ("http", "https"):
                remote_hosts.add(host or "<unknown-host>")

    check_item(board.get("root"))
    for shape in board.get("shapes") or ():
        check_item(shape)
    for conn in board.get("connections") or ():
        check_item(conn)
    for key in ("layers", "scenarios", "steps"):
        for sub in board.get(key) or ():
            if isinstance(sub, dict):
                walk_graph_metadata(sub, used_classes, remote_hosts)


def inline_theme_into_file(source_path: Path) -> None:
    """Prepend canonical theme-classes.d2 into source_path if not already present."""
    src = source_path.read_text(encoding="utf-8")
    if re.search(r"^\s*classes\s*[:.]", src, re.MULTILINE):
        return
    prelude = THEME_CLASSES_PATH.read_text(encoding="utf-8").strip()
    source_path.write_text(f"{prelude}\n\n{src}", encoding="utf-8")


def run_d2(d2_bin: str, args: list[str]) -> None:
    res = subprocess.run([d2_bin, *args], capture_output=True, text=True, check=False)
    if res.returncode != 0:
        msg = (res.stderr or res.stdout).strip()
        print(f"ERROR: d2 failed:\n{msg}", file=sys.stderr)
        raise SystemExit(1)


def check_dir_safe_to_replace(dst: Path) -> None:
    """Refuse to overwrite an existing non-empty directory without our ownership marker."""
    if not dst.exists():
        return
    if not dst.is_dir():
        print(f"ERROR: destination exists and is not a directory: {dst}", file=sys.stderr)
        raise SystemExit(1)
    entries = list(dst.iterdir())
    if entries and not (dst / MANAGED_MARKER).is_file():
        print(
            f"ERROR: refusing to overwrite non-empty unmanaged directory: {dst}\n"
            f"Pass a dedicated output path or remove it manually (missing {MANAGED_MARKER}).",
            file=sys.stderr,
        )
        raise SystemExit(1)


def replace_managed_dir(staged_dir: Path, dst: Path) -> None:
    check_dir_safe_to_replace(dst)
    (staged_dir / MANAGED_MARKER).write_text("managed by d2-diagrams render.py\n", encoding="utf-8")
    backup: Path | None = None
    if dst.exists():
        backup = dst.parent / f".{dst.name}.old.{os.getpid()}"
        os.rename(dst, backup)
    try:
        os.rename(staged_dir, dst)
    except Exception:
        if backup and backup.exists() and not dst.exists():
            os.rename(backup, dst)
        raise
    else:
        if backup and backup.exists():
            shutil.rmtree(backup)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Input .d2 source file")
    parser.add_argument("output", type=Path, nargs="?", help="Output .svg path (default: <input>.svg)")
    parser.add_argument("--layout", choices=("tala", "elk", "dagre"), default="tala", help="Layout engine (default: tala)")
    parser.add_argument("--theme", type=int, default=0, help="D2 theme ID (default: 0 Neutral Default)")
    parser.add_argument("--pad", type=int, default=32, help="Padding in px (default: 32)")
    parser.add_argument("--sketch", action="store_true", help="Enable hand-drawn sketch mode")
    parser.add_argument("--seed", type=str, default=None, help="TALA layout seed(s), e.g. 42")
    parser.add_argument("--target", type=str, default=None, help="Single board target for multi-board diagrams")
    parser.add_argument("--no-png", action="store_true", help="Skip PNG export (not recommended; PNG is required for visual review)")
    parser.add_argument("--no-remote-assets", action="store_true", help="Fail if any compiled `icon:` references remote http(s) URLs")
    parser.add_argument("--untrusted", action="store_true", help="Safe mode for untrusted .d2 files: disables local file reads (--allow-local-files=false) and blocks remote icon URLs")
    parser.add_argument("--inline-theme", action="store_true", help="Prepend canonical theme-classes.d2 into input .d2 if no classes block exists")
    parser.add_argument("--skip-class-lint", action="store_true", help="Skip checking class references against declared classes")
    parser.add_argument("--no-xml-tag", action="store_true", help="Omit XML tag in SVG (for inline HTML)")
    parser.add_argument("--salt", type=str, default=None, help="SVG ID salt for embedding multiple diagrams on one page")
    args = parser.parse_args()

    src = args.input.resolve()
    if src.suffix != ".d2":
        print(f"ERROR: input must end in .d2: {src}", file=sys.stderr)
        return 2
    if not src.is_file():
        print(f"ERROR: input file not found: {src}", file=sys.stderr)
        return 2

    out_svg = (args.output if args.output else src.with_suffix(".svg")).resolve()
    if out_svg.suffix != ".svg":
        print(f"ERROR: output must end in .svg: {out_svg}", file=sys.stderr)
        return 2

    allow_local_files = not args.untrusted
    block_remote = args.no_remote_assets or args.untrusted

    d2_bin, ver = check_d2()
    if args.layout == "tala" and ver < (0, 9, 0):
        print(
            f"WARNING: d2 {ver[0]}.{ver[1]}.{ver[2]} is older than 0.9.0; falling back to --layout=elk.",
            file=sys.stderr,
        )
        args.layout = "elk"

    if args.inline_theme:
        if args.untrusted:
            print("ERROR: --inline-theme cannot be combined with --untrusted.", file=sys.stderr)
            return 2
        inline_theme_into_file(src)

    # 1. Validate syntax with d2 first (enforcing --allow-local-files=false when --untrusted!)
    val_cmd = [d2_bin, "validate"]
    if not allow_local_files:
        val_cmd.append("--allow-local-files=false")
    val_cmd.append(str(src))
    val = subprocess.run(val_cmd, capture_output=True, text=True, check=False)
    if val.returncode != 0:
        print(f"ERROR: d2 validate failed:\n{(val.stderr or val.stdout).strip()}", file=sys.stderr)
        return 1

    # 2. Enforce import graph inspection cap unconditionally when local files are enabled
    source_files = [src] if not allow_local_files else collect_source_files(src)

    # 3. Compiler-accurate inspection via D2 JSON export (no remote fetch!)
    graph = inspect_compiled_graph(d2_bin, src, allow_local_files=allow_local_files)
    used_classes: set[str] = set()
    remote_hosts_set: set[str] = set()
    walk_graph_metadata(graph, used_classes, remote_hosts_set)
    remote_hosts = sorted(remote_hosts_set)

    if block_remote and remote_hosts:
        print(
            "ERROR: remote icon asset(s) blocked (--no-remote-assets / --untrusted):\n"
            f"  hosts: {' '.join(remote_hosts)}",
            file=sys.stderr,
        )
        return 1

    # 4. Class name lint against declared classes (using compiled used_classes!)
    if not args.skip_class_lint and used_classes:
        defined_classes, incomplete = extract_defined_classes(source_files)
        missing = sorted(used_classes - defined_classes)
        if missing:
            if incomplete:
                print(
                    f"WARNING: unresolved class spread import; could not verify class(es): {', '.join(missing)}",
                    file=sys.stderr,
                )
            else:
                print(
                    f"ERROR: undefined D2 class(es) referenced: {', '.join(missing)}\n"
                    "Declare them in `classes: { ... }` (or pass --inline-theme to inject canonical classes).",
                    file=sys.stderr,
                )
                return 1

    # 4. Build common flags
    base_flags = [
        f"--layout={args.layout}",
        f"--theme={args.theme}",
        f"--pad={args.pad}",
        "--bundle",
    ]
    if not allow_local_files:
        base_flags.append("--allow-local-files=false")
    if args.sketch:
        base_flags.append("--sketch")
    if args.seed and args.layout == "tala":
        base_flags.append(f"--tala-seeds={args.seed}")
    if args.target is not None:
        base_flags.append(f"--target={args.target}")

    svg_flags = list(base_flags)
    if args.no_xml_tag:
        svg_flags.append("--no-xml-tag")
    if args.salt is not None:
        svg_flags.append(f"--salt={args.salt}")

    # 5. Stage BOTH SVG and PNG inside out_svg.parent (same filesystem!) before committing
    out_svg.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".d2-render-", dir=out_svg.parent) as tmp:
        tmp_dir = Path(tmp)
        tmp_svg = tmp_dir / out_svg.name
        run_d2(d2_bin, [*svg_flags, str(src), str(tmp_svg)])

        tmp_board_dir = tmp_svg.with_suffix("")
        multi = False
        if tmp_svg.is_file():
            svg_target_dir = None
        elif tmp_board_dir.is_dir():
            multi = True
            svg_target_dir = out_svg.with_suffix("")
            check_dir_safe_to_replace(svg_target_dir)
        else:
            print("ERROR: d2 succeeded but produced no SVG output.", file=sys.stderr)
            return 1

        staged_png_file: Path | None = None
        staged_png_dir: Path | None = None
        png_target_dir: Path | None = None
        if not args.no_png:
            if multi:
                png_target_dir = out_svg.parent / f"{out_svg.stem}-preview"
                check_dir_safe_to_replace(png_target_dir)
                tmp_png = tmp_dir / f"{out_svg.stem}-preview.png"
                run_d2(d2_bin, [*base_flags, str(src), str(tmp_png)])
                cand_dir = tmp_png.with_suffix("")
                if not cand_dir.is_dir():
                    print("ERROR: multi-board PNG export produced no directory.", file=sys.stderr)
                    return 1
                staged_png_dir = cand_dir
            else:
                tmp_png = tmp_dir / f"{out_svg.stem}.png"
                run_d2(d2_bin, [*base_flags, str(src), str(tmp_png)])
                if not tmp_png.is_file():
                    print("ERROR: PNG export produced no file.", file=sys.stderr)
                    return 1
                staged_png_file = tmp_png

        # Commit staged outputs atomically only after BOTH SVG and PNG succeeded
        if multi and svg_target_dir is not None:
            replace_managed_dir(tmp_board_dir, svg_target_dir)
            svg_report = f"{svg_target_dir}/ (multi-board SVGs)"
        else:
            os.replace(tmp_svg, out_svg)
            svg_report = str(out_svg)

        png_report = None
        if staged_png_dir is not None and png_target_dir is not None:
            replace_managed_dir(staged_png_dir, png_target_dir)
            png_report = f"{png_target_dir}/ (multi-board PNGs)"
        elif staged_png_file is not None:
            out_png = out_svg.with_suffix(".png")
            os.replace(staged_png_file, out_png)
            png_report = str(out_png)

    print(f"engine: d2 {ver[0]}.{ver[1]}.{ver[2]} ({args.layout})")
    if remote_hosts:
        print(f"remote_icons: {' '.join(remote_hosts)}")
    print(f"source: {src}")
    print(f"svg: {svg_report}")
    if png_report:
        print(f"png: {png_report}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
