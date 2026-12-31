#!/usr/bin/env bash
# Check (or guide installation of) the local d2 CLI (>= 0.9.0 with built-in TALA).
set -euo pipefail

if ! command -v d2 >/dev/null 2>&1; then
  echo "d2: MISSING"
  echo "Install d2 (>= 0.9.0 for built-in unwatermarked TALA and native PNG export):"
  echo "  macOS:       brew install d2"
  echo "  Linux/macOS: curl -fsSL https://d2lang.com/install.sh | sh -s --"
  echo "  Go:          go install oss.terrastruct.com/d2@latest"
  exit 1
fi

VER="$(d2 --version 2>&1 | head -n 1)"
echo "d2: ok ($VER)"
if d2 layout 2>/dev/null | grep -qi "tala"; then
  echo "tala: ok (built-in)"
else
  echo "tala: unavailable (will use elk)"
fi
