#!/bin/bash
# Satu perintah: ./kliping.sh links.txt   (opsi: --mode halaman --full --show ...)
DIR="$(cd "$(dirname "$0")" && pwd)"
"$DIR/setup.sh" || exit 1
exec "$DIR/.venv/bin/python" "$DIR/kliping.py" "$@"
