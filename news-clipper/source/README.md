# News Clipper (Kliping Berita)

Same-size screenshots of news articles from a list of links, plus a CSV clipping list.
Runs on your own Mac with Google Chrome. No AI, no account, nothing is uploaded anywhere.

Made by Rizky Wicaksono · https://rizky-wicaksono.github.io/news-clipper/
Bahasa Indonesia: see [below](#bahasa-indonesia).

## Use it in your browser

1. Unzip, for example into Documents.
2. Right-click **News Clipper.command** → **Open** → **Open**. macOS asks once because the file came from the internet.
   The first run sets itself up (1-2 minutes).
3. Your browser opens http://localhost:8010. Paste news links, one per line, and click **Take screenshots**.
4. Results appear as a gallery. Click **Download ZIP** (images + CSV) or **CSV**.

Needs: macOS, Python 3 (`python3`) and Google Chrome. Without Chrome, Chromium is downloaded automatically.

## Use it in the Terminal

    cd ~/Documents/news-clipper
    ./clipper.sh links.txt

- `links.txt`: one link per line. A `.csv` with a `url` or `link` column also works.
- Images: `output/<publish date>/<outlet>/<YYYYMMDD>_<outlet>_<headline>.png`
- Clipping list: `output/clippings.csv` (captured, link, outlet, published, headline, file, status), appended on every run.

Options:

    --mode compact|page   compact (default): headline + main photo + caption, 1200x1000
                          page: the page from just above the headline, 1280x1600
    --width / --height    image size
    --no-label            compact without the outlet · date · link line
    --full                also save the whole article as one long image (*_full.png)
    --no-all              do not switch to the single-page version (?page=all on Kompas/Tribun, ?single=1 on Detik)
    --out folder          another output folder
    --show                show the Chrome window while it works
    --overwrite           overwrite files with the same name

## How it works

For each link it opens the article in Chrome without a window, blocks ad and tracker hosts, clicks common
"Accept/Close" buttons, hides pop-ups, cookie banners, floating headers and empty ad boxes, scrolls so lazy images load,
then captures a fixed-size area. The publish date comes from the article's metadata, or from the link.

Use it for your own clipping and monitoring archive. Respect each outlet's terms and do not republish their articles
or photos. Paywalled articles show only what a visitor without a login sees.

## Files

    News Clipper.command   browser version (double-click, or right-click → Open the first time)
    clipper.sh               Terminal version
    setup.sh                 one-time setup (Python environment + Playwright)
    clipper.py               the screenshot engine
    web.py                   local web page for the browser version (localhost:8010, reachable from this Mac only)
    fonts/                   Manrope (the font of rizky-wicaksono.github.io), SIL Open Font License
    example_links.txt        example list of links

---

## Bahasa Indonesia

Kliping berita: screenshot berita dari daftar link, semua dengan ukuran yang sama, plus daftar kliping CSV.
Jalan di Mac Anda sendiri dengan Google Chrome. Tanpa AI, tanpa akun, tidak ada yang diunggah ke mana pun.

**Lewat browser**

1. Ekstrak zip, misalnya ke folder Dokumen.
2. Klik kanan **News Clipper.command** → **Open** → **Open**. macOS bertanya sekali karena file diunduh dari internet.
   Saat pertama jalan, alat ini menyiapkan dirinya sendiri (1-2 menit).
3. Browser membuka http://localhost:8010. Tombol **ID** di kanan atas mengganti bahasa. Paste link berita, satu per baris, lalu klik **Ambil screenshot**.
4. Hasil tampil sebagai galeri. Klik **Download ZIP** (gambar + CSV) atau **CSV**.

Butuh: macOS, Python 3 (`python3`), dan Google Chrome. Kalau Chrome tidak ada, Chromium diunduh otomatis.

**Lewat Terminal**

    cd ~/Documents/news-clipper
    ./clipper.sh links.txt

Hasil ada di folder `output/<tanggal terbit>/<media>/`, daftar klipingnya di `output/clippings.csv`.
Pilihan mode: `--mode compact` (padat: judul + foto utama + keterangan, 1200x1000, bawaan) atau `--mode page`
(halaman: mulai sedikit di atas judul, 1280x1600). `--mode padat` dan `--mode halaman` juga bisa dipakai.
Opsi lain sama dengan daftar di atas.

Pakai untuk arsip kliping dan pemantauan Anda sendiri. Hormati aturan tiap media, dan jangan menerbitkan ulang
artikel atau foto mereka. Artikel berbayar hanya menampilkan apa yang terlihat tanpa login.
