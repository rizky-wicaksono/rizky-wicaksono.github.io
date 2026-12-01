# Kliping Berita

Screenshot berita dari daftar link, semua dengan ukuran yang sama, plus daftar kliping (CSV).
Jalan di Mac Anda sendiri dengan Google Chrome. Tanpa AI, tanpa akun, tidak ada yang diunggah ke mana pun.

Dibuat oleh Rizky Wicaksono · https://rizky-wicaksono.github.io/kliping-berita/

## Cara pakai (tampilan web)

1. Ekstrak zip ini, misalnya ke folder Dokumen.
2. Klik kanan **Kliping Berita.command** → **Open** → **Open** (sekali saja, karena file diunduh dari internet).
   Pertama kali, alat ini menyiapkan dirinya sendiri (1-2 menit).
3. Browser terbuka di http://localhost:8010. Paste link berita (satu per baris), klik **Ambil screenshot**.
4. Hasil tampil sebagai galeri. Klik **Download ZIP** (gambar + CSV) atau **CSV**.

Butuh: macOS, Python 3 (`python3`), dan Google Chrome. Kalau Chrome tidak ada, Chromium diunduh otomatis.

## Cara pakai (Terminal)

    cd ~/Documents/kliping-berita
    ./kliping.sh links.txt

- `links.txt`: 1 link per baris. Bisa juga `.csv` dengan kolom `url` atau `link`.
- Hasil: `hasil/<tanggal terbit>/<media>/<YYYYMMDD>_<media>_<judul>.png`
- Daftar kliping: `hasil/kliping.csv` (waktu ambil, link, media, tanggal terbit, judul, file, status), ditambah tiap run.

Opsi:

    --mode padat|halaman   padat (default): judul + gambar utama + caption, 1200x1000
                           halaman: potongan halaman mulai dari judul, 1280x1600
    --width / --height     ukuran gambar
    --no-label             padat tanpa baris media · tanggal · link di bawah
    --full                 tambah screenshot artikel penuh (*_full.png)
    --no-all               jangan pakai versi satu halaman (?page=all Kompas/Tribun, ?single=1 Detik)
    --out folder           folder hasil lain
    --show                 lihat jendela Chrome saat jalan
    --overwrite            timpa file bernama sama

## Cara kerjanya

Per link: buka di Chrome tanpa jendela, blok domain iklan dan pelacak, klik tombol "Setuju/Tutup",
sembunyikan popup, banner cookie, header melayang, dan kotak iklan kosong, gulir supaya gambar termuat,
lalu potret area tetap. Tanggal terbit dibaca dari metadata artikel (atau dari link).

Hormati aturan tiap media: pakai untuk kliping dan arsip pemantauan Anda sendiri, jangan untuk menerbitkan ulang
isi berita. Situs dengan paywall atau login hanya menampilkan apa yang bisa dilihat tanpa login.

## File

    Kliping Berita.command   tampilan web (klik dua kali / klik kanan → Open)
    kliping.sh               versi Terminal
    setup.sh                 persiapan sekali jalan (venv + Playwright)
    kliping.py               mesin screenshot
    web.py                   server lokal untuk tampilan web (localhost:8010, hanya bisa dibuka dari Mac ini)
    contoh_links.txt         contoh daftar link
