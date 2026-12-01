#!/bin/bash
# Double-click in Finder: opens Kliping Berita in your browser (http://localhost:8010)
DIR="$(cd "$(dirname "$0")" && pwd)"
"$DIR/setup.sh" || { read -p "Press Enter to close"; exit 1; }
if lsof -iTCP:8010 -sTCP:LISTEN >/dev/null 2>&1; then open http://localhost:8010; exit 0; fi
exec "$DIR/.venv/bin/python" "$DIR/web.py"
