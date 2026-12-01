#!/bin/bash
# One command: ./clipper.sh links.txt   (options: --mode page, --full, --show; see --help)
DIR="$(cd "$(dirname "$0")" && pwd)"
"$DIR/setup.sh" || exit 1
exec "$DIR/.venv/bin/python" "$DIR/clipper.py" "$@"
