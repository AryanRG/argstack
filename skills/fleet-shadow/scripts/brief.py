"""Publish an opt-in, project-local Shadow brief, leaving an unchanged one untouched."""

import json
import os
from pathlib import Path
import re
import sys
import tempfile


def publish(root: Path, environment: str, project: str, shadow: str, body: str) -> bool:
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9:._-]{0,199}", project):
        raise ValueError("Use the exact local project ID")
    folder = root / project
    if root.is_symlink() or folder.is_symlink() or (folder / "route.json").is_symlink():
        raise ValueError("Use a local project directory")
    route = json.loads((folder / "route.json").read_text(encoding="utf-8"))
    if (
        not environment
        or not shadow
        or (route.get("environmentId"), route.get("projectId"), route.get("shadowId"))
        != (environment, project, shadow)
    ):
        raise ValueError("Only the registered Shadow should update this project")
    if len(body.encode()) > 16384:
        raise ValueError("Keep the brief under 16 KiB")
    body = body.strip()
    lines = body.splitlines()
    if "\0" in body:
        raise ValueError("Remove invalid characters from the brief")
    for i, key in enumerate(("Now:", "Next:", "Needs you:", "Evidence:")):
        if (
            i >= len(lines)
            or not lines[i].startswith(key)
            or not lines[i][len(key) :].strip()
        ):
            raise ValueError(f"Line {i+1} needs a value after {key}")
    dest = folder / "STATUS.md"
    if dest.is_symlink() or (dest.exists() and not dest.is_file()):
        raise ValueError("Expected a regular status file")
    text = "\n".join(lines) + "\n"
    if dest.is_file() and dest.read_text(encoding="utf-8") == text:
        return False
    with tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=folder, delete=False
    ) as f:
        path = Path(f.name)
        try:
            f.write(text)
            f.flush()
            if json.loads((folder / "route.json").read_text(encoding="utf-8")) != route:
                raise ValueError("Project binding changed")
            os.replace(path, dest)
        finally:
            path.unlink(missing_ok=True)
    return True


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Usage: brief.py PROJECT_ID SHADOW_THREAD_ID < brief.txt")
    home = Path.home()
    try:
        env = (
            Path(os.environ.get("T3CODE_HOME") or home / ".t3")
            / "userdata/environment-id"
        )
        changed = publish(
            home / ".local/share/t3-fleet",
            env.read_text().strip(),
            sys.argv[1],
            sys.argv[2],
            sys.stdin.read(16385),
        )
    except (ValueError, OSError, AttributeError) as error:
        sys.exit(f"Brief unchanged. {error}")
    print("Brief updated" if changed else "Brief unchanged")
