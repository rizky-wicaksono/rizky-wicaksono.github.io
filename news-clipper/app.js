/* News Clipper: page language switch and example tabs. The tool itself is the download; this page sends nothing anywhere. */
(function () {
  "use strict";
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const SITE = "https://rizky-wicaksono.github.io";

  const U = {
    en: {
      skip: "Skip to the tool", navTools: "Tools", navWork: "Work", navGuides: "PR Guides", navContact: "Contact", crumb: "← All tools",
      h1: "Clipo (News Clipper)",
      lead: "Paste a list of news links and get a screenshot of each article at the same size: headline, main photo and caption. Files are sorted by date and outlet, with a CSV clipping list for your report.",
      trust1: "Free", trust2: "Runs on your Mac", trust3: "No AI, no account",
      sEx: "What you get", exPadat: "Compact (1200×1000)", exHalaman: "Page (1280×1600)",
      capPadat: "Compact: only the headline, byline, main photo and caption, with a line for outlet, date and link. The article and outlet here are made up.",
      capHalaman: "Page: the page as a reader sees it, cut at a fixed size from just above the headline. The article and outlet here are made up.",
      altPadat: "Example: compact clipping of a sample article, with headline, byline, photo and caption, and a line with outlet, date and link",
      altHalaman: "Example: page clipping of a sample article, from the site header down through the headline, photo and first paragraphs",
      sDl: "Download", dlBtn: "Download Clipo (.zip, 100 KB)",
      req1: "macOS with Google Chrome", req2: "Python 3 (the tool installs the rest on first run)", req3: "About 5 to 15 seconds per link",
      termLead: "Prefer the Terminal? One command:",
      sWhat: "What it does",
      w1: "Reads links from a text file (one per line) or a CSV with a url column, or from the paste box in its own page.",
      w2: "Opens each article in Chrome, accepts or closes cookie banners and pop-ups, and hides floating headers and empty ad boxes.",
      w3: "Uses the single-page version of multi-page articles (Kompas, Tribun, Detik) so nothing is cut off.",
      w4: "Saves every screenshot at the same size with the outlet's logo on top, named date_outlet_headline.png, in one folder per date.",
      w5: "Writes a CSV clipping list: link, outlet, publish date, headline, file and status. Failed links are listed, not skipped silently.",
      sHow: "How to use it",
      s1: "Download the zip and unzip it, for example into Documents.",
      s2: "Right-click “News Clipper.command” and choose Open, then Open again. macOS asks once because the file came from the internet.",
      s3: "A page opens in your browser. Paste the links, one per line, and click Take screenshots.",
      s4: "Check the gallery, then click Download ZIP for the images and the CSV.",
      sLim: "Privacy and limits",
      l1: "Everything runs on your own Mac. The page it opens is only reachable from that Mac (localhost), the links you paste are not sent to me or anyone else, and there is no AI step.",
      l2: "The crop is found automatically from the headline and the first large photo. Unusual layouts can come out off; the Page mode is the fallback. Paywalled articles show only what a visitor without a login sees.",
      l3: "Use it for your own clipping and monitoring archive. Respect each outlet's terms, and do not republish their articles or photos.",
      foot: "Clipo (News Clipper) is made by Rizky Wicaksono, public relations engineer. Free to use.",
      footTools: "All tools", footHome: "Portfolio", footSrc: "Source on GitHub",
      fTag: "Public relations consultant in Jakarta.", fSite: "Site", fAbout: "About", fWork: "Selected work", fGuides: "PR Guides", fExp: "Experience", fTools: "Tools", fElse: "Elsewhere", fEmail: "Email", fTop: "Back to top ↑",
      title: "Clipo (News Clipper): same-size news screenshots and a clipping list",
    },
    id: {
      skip: "Langsung ke alat", navTools: "Tools", navWork: "Karya", navGuides: "Panduan PR", navContact: "Kontak", crumb: "← Semua alat",
      h1: "Clipo (News Clipper)",
      lead: "Buat kliping berita dengan cepat: paste daftar link berita, lalu dapatkan screenshot tiap artikel dengan ukuran yang sama: judul, foto utama, dan keterangannya. File tersusun per tanggal dan media, plus daftar kliping CSV untuk laporan Anda.",
      trust1: "Gratis", trust2: "Jalan di Mac Anda", trust3: "Tanpa AI, tanpa akun",
      sEx: "Contoh hasil", exPadat: "Padat (1200×1000)", exHalaman: "Halaman (1280×1600)",
      capPadat: "Padat: hanya judul, penulis, foto utama, dan keterangannya, dengan baris media, tanggal, dan link. Artikel dan media di contoh ini fiktif.",
      capHalaman: "Halaman: tampilan halaman seperti yang dilihat pembaca, dipotong dengan ukuran tetap mulai sedikit di atas judul. Artikel dan media di contoh ini fiktif.",
      altPadat: "Contoh: kliping padat dari artikel contoh, berisi judul, penulis, foto, dan keterangan, serta baris media, tanggal, dan link",
      altHalaman: "Contoh: kliping halaman dari artikel contoh, dari header situs sampai judul, foto, dan paragraf awal",
      sDl: "Unduh", dlBtn: "Unduh Clipo (.zip, 100 KB)",
      req1: "macOS dengan Google Chrome", req2: "Python 3 (sisanya dipasang otomatis saat pertama jalan)", req3: "Sekitar 5 sampai 15 detik per link",
      termLead: "Lebih suka Terminal? Satu perintah:",
      sWhat: "Yang dilakukan",
      w1: "Membaca link dari file teks (satu per baris) atau CSV dengan kolom url, atau dari kotak paste di halamannya sendiri.",
      w2: "Membuka tiap artikel di Chrome, menyetujui atau menutup banner cookie dan popup, serta menyembunyikan header melayang dan kotak iklan kosong.",
      w3: "Memakai versi satu halaman untuk artikel berhalaman banyak (Kompas, Tribun, Detik) supaya tidak ada yang terpotong.",
      w4: "Menyimpan semua screenshot dengan ukuran sama dan logo media di atasnya, bernama tanggal_media_judul.png, dalam satu folder per tanggal.",
      w5: "Menulis daftar kliping CSV: link, media, tanggal terbit, judul, file, dan status. Link yang gagal tetap tercatat.",
      sHow: "Cara pakai",
      s1: "Unduh zip dan ekstrak, misalnya ke folder Dokumen.",
      s2: "Klik kanan “News Clipper.command”, pilih Open, lalu Open lagi. macOS bertanya sekali karena file diunduh dari internet.",
      s3: "Sebuah halaman terbuka di browser. Paste link, satu per baris, lalu klik Ambil screenshot (tombol ID di kanan atas mengganti bahasa alatnya).",
      s4: "Cek galerinya, lalu klik Download ZIP untuk gambar dan CSV-nya.",
      sLim: "Privasi dan batasan",
      l1: "Semuanya jalan di Mac Anda sendiri. Halaman yang dibuka hanya bisa diakses dari Mac itu (localhost), link yang Anda paste tidak dikirim ke saya atau siapa pun, dan tidak ada langkah AI.",
      l2: "Area potong ditentukan otomatis dari judul dan foto besar pertama. Tata letak yang tidak biasa bisa meleset; mode Halaman jadi cadangannya. Artikel berbayar hanya menampilkan apa yang terlihat tanpa login.",
      l3: "Pakai untuk arsip kliping dan pemantauan Anda sendiri. Hormati aturan tiap media, dan jangan menerbitkan ulang artikel atau foto mereka.",
      foot: "Clipo (News Clipper) dibuat oleh Rizky Wicaksono, public relations engineer. Gratis dipakai.",
      footTools: "Semua alat", footHome: "Portofolio", footSrc: "Kode di GitHub",
      fTag: "Konsultan public relations di Jakarta.", fSite: "Situs", fAbout: "Tentang", fWork: "Karya pilihan", fGuides: "Panduan PR", fExp: "Pengalaman", fTools: "Tools", fElse: "Di tempat lain", fEmail: "Email", fTop: "Kembali ke atas ↑",
      title: "Clipo (News Clipper): kliping berita dengan screenshot ukuran seragam",
    },
  };

  let ui = new URLSearchParams(location.search).get("lang") || ((navigator.language || "").toLowerCase().startsWith("id") ? "id" : "en");
  if (!U[ui]) ui = "en";
  let ex = "padat";
  const t = (k) => U[ui][k];

  function showEx() {
    $$("[data-ex]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.ex === ex)));
    const img = $("#exImg");
    img.src = `images/example-${ex === "padat" ? "compact" : "page"}.png`;
    img.width = ex === "padat" ? 1200 : 1280; img.height = ex === "padat" ? 1000 : 1600;
    img.alt = t(ex === "padat" ? "altPadat" : "altHalaman");
    $("#exCap").textContent = t(ex === "padat" ? "capPadat" : "capHalaman");
  }

  function applyUi() {
    document.documentElement.lang = ui;
    $$("[data-i]").forEach((el) => { const v = U[ui][el.dataset.i]; if (typeof v === "string") el.textContent = v; });
    $$("[data-ui-lang]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.uiLang === ui)));
    const pre = ui === "id" ? "/id" : "";
    const hrefs = { home: `${SITE}${pre}/`, tools: `${SITE}${pre}/tools/`, work: `${SITE}${pre}/#work`, guides: `${SITE}${pre}/guides/`, contact: `${SITE}${pre}/#contact`, about: `${SITE}${pre}/#about`, hguides: `${SITE}${pre}/#guides`, exp: `${SITE}${pre}/about/` };
    $$("[data-href]").forEach((a) => { a.href = hrefs[a.dataset.href]; });
    const jk = document.getElementById("jkt"); if (jk) jk.dataset.loc = ui === "id" ? "id-ID" : "en-GB";
    document.title = t("title");
    showEx();
  }

  $$("[data-ex]").forEach((b) => b.addEventListener("click", () => { ex = b.dataset.ex; showEx(); }));
  $$("[data-ui-lang]").forEach((b) => b.addEventListener("click", () => {
    ui = b.dataset.uiLang;
    const u = new URL(location.href); u.searchParams.set("lang", ui); history.replaceState(null, "", u);
    applyUi();
  }));
  applyUi();
})();
