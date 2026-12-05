#!/bin/bash
# First-run setup, called by clipper.sh and "News Clipper.command". Makes a private Python
# environment in .venv with Playwright; downloads Chromium only if Google Chrome is missing.
DIR="$(cd "$(dirname "$0")" && pwd)"
"$DIR/.venv/bin/python" -c "import playwright" >/dev/null 2>&1 && exit 0   # set up already (a half-finished setup is retried)
command -v python3 >/dev/null || { echo "Python 3 is needed. Install it from https://www.python.org/downloads/ and run this again."; exit 1; }
echo "First-time setup (once, 1-2 minutes)..."
python3 -m venv "$DIR/.venv" && "$DIR/.venv/bin/pip" install -q playwright || { echo "Setup failed. Check the internet connection and run News Clipper again."; exit 1; }
if [ ! -d "/Applications/Google Chrome.app" ]; then
  echo "Google Chrome not found, downloading Chromium for Playwright..."
  "$DIR/.venv/bin/python" -m playwright install chromium || exit 1
fi
