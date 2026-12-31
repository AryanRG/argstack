#!/usr/bin/env bash
# Set up (or verify) the offline Excalidraw local rendering runtime.
# Installs pinned npm dependencies into ~/.cache/diagramming-skill/excalidraw-runtime/<hash>/
# and bundles Excalidraw ESM chunks locally. Never downloads a browser.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
SKILL_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
RUNTIME_SRC="$SKILL_DIR/runtime"
LOCKFILE="$RUNTIME_SRC/package-lock.json"
PKGFILE="$RUNTIME_SRC/package.json"

CHECK_ONLY=0
if [ "${1:-}" = "--check-only" ]; then
  CHECK_ONLY=1
fi

if ! command -v node >/dev/null 2>&1; then
  echo "node: MISSING (Node.js 20+ required)" >&2
  exit 1
fi
NODE_MAJOR="$(node -p 'process.versions.node.split(".")[0]' 2>/dev/null || echo 0)"
if [ "$NODE_MAJOR" -lt 20 ]; then
  echo "node: UNSUPPORTED ($(node -v) found; Node.js 20+ required)" >&2
  exit 1
fi
if ! command -v npm >/dev/null 2>&1; then
  echo "npm: MISSING" >&2
  exit 1
fi

hash_file() {
  if command -v shasum >/dev/null 2>&1; then
    shasum -a 256 "$1" | awk '{print substr($1,1,16)}'
  elif command -v sha256sum >/dev/null 2>&1; then
    sha256sum "$1" | awk '{print substr($1,1,16)}'
  else
    python3 -c 'import hashlib,sys; print(hashlib.sha256(open(sys.argv[1],"rb").read()).hexdigest()[:16])' "$1"
  fi
}

RAW_OS="$(uname -s | tr '[:upper:]' '[:lower:]')"
RAW_ARCH="$(uname -m | tr '[:upper:]' '[:lower:]')"
case "$RAW_ARCH" in
  aarch64) NORM_ARCH="arm64" ;;
  x86_64|amd64) NORM_ARCH="x64" ;;
  *) NORM_ARCH="$RAW_ARCH" ;;
esac
PLATFORM="${RAW_OS}-${NORM_ARCH}"
LOCK_HASH="$(hash_file "$LOCKFILE")"
CACHE_BASE="${XDG_CACHE_HOME:-$HOME/.cache}/diagramming-skill/excalidraw-runtime"
RUNTIME_DIR="$CACHE_BASE/${PLATFORM}-${LOCK_HASH}"
READY_MARKER="$RUNTIME_DIR/.ready"

detect_browser() {
  if [ -n "${EXCALIDRAW_BROWSER_PATH:-}" ] && [ -x "$EXCALIDRAW_BROWSER_PATH" ]; then
    echo "$EXCALIDRAW_BROWSER_PATH"
    return 0
  fi
  node -e '
    const fs = require("node:fs");
    const path = require("node:path");
    const os = require("node:os");
    const home = os.homedir();
    const semverDesc = (a, b) => {
      const pa = a.match(/\d+/g)?.map(Number) || [0];
      const pb = b.match(/\d+/g)?.map(Number) || [0];
      for (let i = 0; i < Math.max(pa.length, pb.length); i++) {
        const d = (pb[i] || 0) - (pa[i] || 0);
        if (d !== 0) return d;
      }
      return b.localeCompare(a);
    };
    const candidates = [];
    // 1. T3 chrome-headless-shell
    for (const archDir of ["mac-arm64", "mac-x64", "linux64"]) {
      const base = path.join(home, ".t3/tools/chrome-headless-shell", archDir);
      if (fs.existsSync(base)) {
        for (const ver of fs.readdirSync(base).sort(semverDesc)) {
          candidates.push(path.join(base, ver, "chrome-headless-shell"));
        }
      }
    }
    // 2. Playwright cached headless shell
    for (const pwBase of [
      path.join(home, "Library/Caches/ms-playwright"),
      path.join(home, ".cache/ms-playwright"),
    ]) {
      if (fs.existsSync(pwBase)) {
        const dirs = fs.readdirSync(pwBase).filter(d => d.startsWith("chromium_headless_shell-")).sort(semverDesc);
        for (const d of dirs) {
          for (const sub of ["chrome-headless-shell-mac-arm64", "chrome-headless-shell-mac-x64", "chrome-mac", "chrome-linux"]) {
            candidates.push(path.join(pwBase, d, sub, "chrome-headless-shell"));
          }
        }
      }
    }
    // 3. System Chrome / Chromium
    candidates.push(
      "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
      "/Applications/Chromium.app/Contents/MacOS/Chromium",
      "/usr/bin/google-chrome",
      "/usr/bin/chromium",
      "/usr/bin/chromium-browser"
    );
    for (const c of candidates) {
      try {
        fs.accessSync(c, fs.constants.X_OK);
        console.log(c);
        process.exit(0);
      } catch {}
    }
    process.exit(1);
  ' 2>/dev/null || return 1
}

BROWSER_BIN="$(detect_browser || true)"

if [ "$CHECK_ONLY" -eq 1 ]; then
  if [ -f "$READY_MARKER" ]; then
    echo "runtime: ok ($RUNTIME_DIR)"
  else
    echo "runtime: MISSING (run: bash \"$SCRIPT_DIR/setup.sh\")"
  fi
  if [ -n "$BROWSER_BIN" ]; then
    echo "browser: ok ($BROWSER_BIN)"
  else
    echo "browser: MISSING (install Google Chrome or set EXCALIDRAW_BROWSER_PATH)"
  fi
  if [ -f "$READY_MARKER" ] && [ -n "$BROWSER_BIN" ]; then
    exit 0
  fi
  exit 1
fi

if [ -z "$BROWSER_BIN" ]; then
  echo "ERROR: No local Chrome/Chromium headless binary found." >&2
  echo "Install Google Chrome or set EXCALIDRAW_BROWSER_PATH to a Chromium executable." >&2
  exit 1
fi

if [ -f "$READY_MARKER" ]; then
  echo "runtime: ok ($RUNTIME_DIR)"
  echo "browser: ok ($BROWSER_BIN)"
  exit 0
fi

mkdir -p "$CACHE_BASE"
LOCK_DIR="$CACHE_BASE/.lock-${PLATFORM}-${LOCK_HASH}"
TRIES=0
while ! mkdir "$LOCK_DIR" 2>/dev/null; do
  if [ -f "$READY_MARKER" ]; then
    echo "runtime: ok ($RUNTIME_DIR)"
    echo "browser: ok ($BROWSER_BIN)"
    exit 0
  fi
  TRIES=$((TRIES + 1))
  if [ "$TRIES" -gt 120 ]; then
    echo "ERROR: timed out waiting for setup lock at $LOCK_DIR" >&2
    exit 1
  fi
  sleep 1
done

TMP_DIR="${RUNTIME_DIR}.tmp.$$"
cleanup() {
  rm -rf "$TMP_DIR" "$LOCK_DIR"
}
trap cleanup EXIT

if [ -f "$READY_MARKER" ]; then
  echo "runtime: ok ($RUNTIME_DIR)"
  echo "browser: ok ($BROWSER_BIN)"
  exit 0
fi

mkdir -p "$TMP_DIR"
cp "$PKGFILE" "$TMP_DIR/package.json"
cp "$LOCKFILE" "$TMP_DIR/package-lock.json"

echo "Installing pinned Excalidraw runtime into cache ($RUNTIME_DIR)..."
PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1 npm --prefix "$TMP_DIR" ci --no-audit --no-fund --ignore-scripts

cat > "$TMP_DIR/entry.js" <<'JS'
export { convertToExcalidrawElements, exportToSvg, FONT_FAMILY } from "@excalidraw/excalidraw";
JS

"$TMP_DIR/node_modules/.bin/esbuild" \
  "$TMP_DIR/entry.js" \
  "$TMP_DIR/node_modules/@excalidraw/excalidraw/dist/prod/subset-worker.chunk.js" \
  --bundle \
  --format=esm \
  --splitting \
  --minify \
  --define:process.env.NODE_ENV=\"production\" \
  --define:process.env.IS_PREACT=\"false\" \
  --outdir="$TMP_DIR/bundle"

touch "$TMP_DIR/.ready"
mv "$TMP_DIR" "$RUNTIME_DIR"

echo "runtime: ok ($RUNTIME_DIR)"
echo "browser: ok ($BROWSER_BIN)"
