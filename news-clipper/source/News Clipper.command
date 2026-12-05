#!/bin/bash
# Double-click in Finder: opens News Clipper in your browser (http://localhost:8010)
DIR="$(cd "$(dirname "$0")" && pwd)"
"$DIR/setup.sh" || { read -p "Press Enter to close"; exit 1; }
PORT="${NEWS_CLIPPER_PORT:-8010}"
if lsof -iTCP:"$PORT" -sTCP:LISTEN >/dev/null 2>&1; then open "http://localhost:$PORT"; exit 0; fi
exec "$DIR/.venv/bin/python" "$DIR/web.py"
