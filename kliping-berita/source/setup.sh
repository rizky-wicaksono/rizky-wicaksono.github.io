#!/bin/bash
# First-run setup, called by kliping.sh and "Kliping Berita.command". Makes a private Python
# environment in .venv with Playwright; downloads Chromium only if Google Chrome is missing.
DIR="$(cd "$(dirname "$0")" && pwd)"
[ -x "$DIR/.venv/bin/python" ] && exit 0
command -v python3 >/dev/null || { echo "Python 3 is needed. Install it from https://www.python.org/downloads/ and run this again."; exit 1; }
echo "First-time setup (once, 1-2 minutes)..."
python3 -m venv "$DIR/.venv" && "$DIR/.venv/bin/pip" install -q playwright || exit 1
if [ ! -d "/Applications/Google Chrome.app" ]; then
  echo "Google Chrome not found, downloading Chromium for Playwright..."
  "$DIR/.venv/bin/python" -m playwright install chromium || exit 1
fi
