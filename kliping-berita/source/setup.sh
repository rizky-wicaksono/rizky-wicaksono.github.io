#!/bin/bash
# Dipanggil otomatis oleh kliping.sh / "Kliping Berita.command" saat pertama kali jalan.
DIR="$(cd "$(dirname "$0")" && pwd)"
[ -x "$DIR/.venv/bin/python" ] && exit 0
command -v python3 >/dev/null || { echo "Butuh Python 3. Install dari https://www.python.org/downloads/ lalu jalankan lagi."; exit 1; }
echo "Persiapan pertama (sekali saja, 1-2 menit)..."
python3 -m venv "$DIR/.venv" && "$DIR/.venv/bin/pip" install -q playwright || exit 1
if [ ! -d "/Applications/Google Chrome.app" ]; then
  echo "Google Chrome tidak ditemukan, unduh Chromium untuk Playwright..."
  "$DIR/.venv/bin/python" -m playwright install chromium || exit 1
fi
