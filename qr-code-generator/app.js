/* QR Code Generator: page logic. Everything stays in this tab; nothing is sent anywhere.
   Uses qrcodegen (qrcodegen.js, Project Nayuki, MIT) to build the pattern; drawing, checks and export are here. */
(function () {
  "use strict";
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const esc = (s) => String(s == null ? "" : s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const SITE = "https://rizky-wicaksono.github.io";
  const Q = qrcodegen.QrCode;
  const ECC = { L: Q.Ecc.LOW, M: Q.Ecc.MEDIUM, Q: Q.Ecc.QUARTILE, H: Q.Ecc.HIGH };

  // ------------------------------------------------------------------ interface text
  const U = {
    en: {
      skip: "Skip to the tool", navTools: "Tools", navWork: "Work", navGuides: "PR Guides", navContact: "Contact", crumb: "← All tools",
      h1: "QR Code Generator",
      lead: "Make a QR code for a press kit, an event banner or a business card. Pick colours, error correction and a logo, then download PNG or SVG for print.",
      trust1: "Free, no sign-up", trust2: "No watermark, no expiry", trust3: "Nothing is uploaded",
      sContent: "What the code opens", kindLegend: "Type", kindUrl: "Link", kindText: "Plain text",
      dataUrl: "Link (URL)", dataText: "Text", dataUrlPh: "https://example.com/press-kit", dataTextPh: "e.g. Booth B12, Hall 3. Ask for Rizky.",
      utmSum: "Track scans with campaign tags (optional)",
      utmHelp: "Adds UTM tags so scans show up as their own line in Google Analytics or Plausible. Use a different source for each printed item. Longer links make denser codes.",
      utmSourcePh: "e.g. press-kit", utmCampaignPh: "e.g. launch-2026",
      sPreview: "Preview and download", empty: "Type a link or some text to make a code.",
      pngSize: "PNG size", dlPng: "Download PNG", dlSvg: "Download SVG (for print)",
      sLook: "Look (optional)", fg: "Code colour", bg: "Background", swap: "Swap colours", resetColors: "Black on white",
      eccLegend: "Error correction",
      eccHelp: "L = Low, M = Medium, Q = Quartile, H = High. The percentage is how much of the code can be dirty, torn or covered and still scan. Higher means a denser code. M suits most print; use H for a logo or for banners outdoors.",
      margin: "Quiet zone (white border)",
      sLogo: "Logo in the middle (optional)", logoPick: "Choose logo image", logoRemove: "Remove logo",
      logoHelp: "A logo covers part of the code, so error correction switches to H while a logo is on. Keep it small. The image stays on this device.",
      logoSize: "Logo size", logoPlate: "Put a background-colour box behind the logo",
      sPrivacy: "Privacy and limits",
      priv1: "Everything happens in this browser tab. Your link, text and logo are not uploaded, and this page makes no network requests while you work. Nothing is saved.",
      priv2: "This is a static QR code: the link is written into the pattern itself. It never expires and needs no account, but you cannot change where it points after printing. Point it at a page you control.",
      priv3: "This page cannot scan its own code. Before you print, scan the downloaded file with two different phones, at the size you will print it.",
      guideLead: "Printing a code for a press kit or an event? Read why a QR code is a promise, and how to keep it:", guideLink: "read the guide",
      foot: "QR Code Generator is made by Rizky Wicaksono, public relations engineer. Free to use, no watermark. Your link never leaves this browser.",
      footTools: "All tools", footHome: "Portfolio", footSrc: "Source on GitHub",
      title: "Free QR Code Generator: PNG and SVG, no watermark, nothing uploaded",
      previewLabel: (s) => `QR code that opens: ${s}`,
      encodes: (s) => `The code will open: `,
      added: "https:// added",
      meta: (v, n, e) => `Version ${v} · ${n} × ${n} modules · error correction ${e}`,
      ratio: (r) => `Contrast <b>${r}:1</b>`,
      ratioGood: " · good for scanning", ratioLow: " · too low", ratioMid: " · on the low side",
      hBadContrast: "The two colours are too close. Many phones will not read this. Aim for a dark code on a light background with a contrast of at least 4.5:1.",
      hMidContrast: "Contrast is on the low side. It may scan on a screen but fail on matte paper or in dim light. Darken the code colour.",
      hInverted: "The code is lighter than its background. Newer iPhone and Android cameras read this, but many older scanner apps do not. A dark code on a light background is safest.",
      hMargin: "The quiet zone is under 4 modules. That is fine only if the code sits on plain background colour with space around it. Next to text or a photo, it may not scan.",
      hDense: (v) => `This is a dense code (version ${v}). Print it larger, use a shorter link, or lower the error correction.`,
      hHttp: "This link starts with http://. Some phones show a “not secure” warning. Use https:// if the site supports it.",
      hSpace: "The link contains a space. Phones may cut the link at the space. Remove it or replace it with %20.",
      hTooLong: "That is too long for a QR code. Use a shorter link (a page on your own site, for example) or less text.",
      hLogoEcc: "Error correction is set to H because of the logo.",
      hScan: "Scan the download with two phones before you print.",
      hLogoErr: "That image could not be opened. Use a PNG, JPG, SVG or WebP file.",
      printsize: (cm, mm) => `<b>Print size:</b> at least <b>${cm} cm</b> wide for close scanning, such as a business card or a press kit (about ${mm} mm per module). A good rule for anything further away: width = scanning distance ÷ 10, so a banner read from 3 m needs about 30 cm.`,
      saved: (f) => `Saved ${f}.`,
    },
    id: {
      skip: "Langsung ke alat", navTools: "Tools", navWork: "Karya", navGuides: "Panduan PR", navContact: "Kontak", crumb: "← Semua tools",
      h1: "Pembuat QR Code",
      lead: "Buat QR code untuk press kit, spanduk acara, atau kartu nama. Pilih warna, tingkat koreksi kesalahan, dan logo, lalu unduh PNG atau SVG untuk dicetak.",
      trust1: "Gratis, tanpa daftar", trust2: "Tanpa watermark, tidak kedaluwarsa", trust3: "Tidak ada yang diunggah",
      sContent: "Isi QR code", kindLegend: "Jenis", kindUrl: "Tautan", kindText: "Teks biasa",
      dataUrl: "Tautan (URL)", dataText: "Teks", dataUrlPh: "https://contoh.com/press-kit", dataTextPh: "mis. Booth B12, Hall 3. Cari Rizky.",
      utmSum: "Lacak pindaian dengan tag kampanye (opsional)",
      utmHelp: "Menambahkan tag UTM supaya pindaian tercatat terpisah di Google Analytics atau Plausible. Pakai source berbeda untuk tiap barang cetak. Tautan yang lebih panjang membuat kode lebih rapat.",
      utmSourcePh: "mis. press-kit", utmCampaignPh: "mis. peluncuran-2026",
      sPreview: "Pratinjau dan unduh", empty: "Ketik tautan atau teks untuk membuat kode.",
      pngSize: "Ukuran PNG", dlPng: "Unduh PNG", dlSvg: "Unduh SVG (untuk cetak)",
      sLook: "Tampilan (opsional)", fg: "Warna kode", bg: "Latar", swap: "Tukar warna", resetColors: "Hitam di atas putih",
      eccLegend: "Koreksi kesalahan",
      eccHelp: "L = rendah (Low), M = sedang (Medium), Q = kuartil (Quartile), H = tinggi (High). Persentasenya menunjukkan seberapa banyak bagian kode yang boleh kotor, sobek, atau tertutup dan tetap terbaca. Makin tinggi, kode makin rapat. M cocok untuk kebanyakan cetakan; pakai H untuk logo atau spanduk di luar ruangan.",
      margin: "Zona kosong (bingkai putih)",
      sLogo: "Logo di tengah (opsional)", logoPick: "Pilih gambar logo", logoRemove: "Hapus logo",
      logoHelp: "Logo menutup sebagian kode, jadi koreksi kesalahan otomatis jadi H selama ada logo. Buat tetap kecil. Gambar tetap di perangkat ini.",
      logoSize: "Ukuran logo", logoPlate: "Beri kotak warna latar di belakang logo",
      sPrivacy: "Privasi dan batasan",
      priv1: "Semua proses terjadi di tab browser ini. Tautan, teks, dan logo Anda tidak diunggah, dan halaman ini tidak membuat permintaan jaringan selama Anda bekerja. Tidak ada yang disimpan.",
      priv2: "Ini QR code statis: tautannya tertulis langsung di pola kode. Tidak pernah kedaluwarsa dan tidak butuh akun, tapi tujuannya tidak bisa diubah setelah dicetak. Arahkan ke halaman yang Anda kendalikan.",
      priv3: "Halaman ini tidak bisa memindai kodenya sendiri. Sebelum mencetak, pindai file unduhan dengan dua ponsel berbeda, di ukuran yang akan dicetak.",
      guideLead: "Mau mencetak QR code untuk press kit atau acara? Baca kenapa QR code adalah sebuah janji, dan cara menepatinya:", guideLink: "baca panduannya",
      foot: "Pembuat QR Code dibuat oleh Rizky Wicaksono, public relations engineer. Gratis, tanpa watermark. Tautan Anda tidak pernah keluar dari browser ini.",
      footTools: "Semua tools", footHome: "Portofolio", footSrc: "Kode sumber di GitHub",
      title: "Pembuat QR Code gratis: PNG dan SVG, tanpa watermark, tidak diunggah",
      previewLabel: (s) => `QR code yang membuka: ${s}`,
      encodes: () => `Kode ini akan membuka: `,
      added: "https:// ditambahkan",
      meta: (v, n, e) => `Versi ${v} · ${n} × ${n} modul · koreksi kesalahan ${e}`,
      ratio: (r) => `Kontras <b>${r}:1</b>`,
      ratioGood: " · bagus untuk dipindai", ratioLow: " · terlalu rendah", ratioMid: " · agak rendah",
      hBadContrast: "Dua warnanya terlalu mirip. Banyak ponsel tidak akan bisa membacanya. Usahakan kode gelap di atas latar terang dengan kontras minimal 4,5:1.",
      hMidContrast: "Kontrasnya agak rendah. Mungkin terbaca di layar, tapi gagal di kertas doff atau cahaya redup. Gelapkan warna kode.",
      hInverted: "Kodenya lebih terang dari latarnya. Kamera iPhone dan Android baru bisa membacanya, tapi banyak aplikasi pemindai lama tidak. Kode gelap di atas latar terang paling aman.",
      hMargin: "Zona kosong kurang dari 4 modul. Ini aman hanya kalau kode berada di latar polos dengan ruang di sekitarnya. Kalau mepet teks atau foto, bisa gagal dipindai.",
      hDense: (v) => `Kode ini rapat (versi ${v}). Cetak lebih besar, pakai tautan lebih pendek, atau turunkan koreksi kesalahan.`,
      hHttp: "Tautan ini diawali http://. Sebagian ponsel menampilkan peringatan “tidak aman”. Pakai https:// kalau situsnya mendukung.",
      hSpace: "Tautan ini berisi spasi. Ponsel bisa memotong tautan di spasi itu. Hapus atau ganti dengan %20.",
      hTooLong: "Terlalu panjang untuk QR code. Pakai tautan yang lebih pendek (misalnya halaman di situs sendiri) atau teks yang lebih sedikit.",
      hLogoEcc: "Koreksi kesalahan diatur ke H karena ada logo.",
      hScan: "Pindai file unduhan dengan dua ponsel sebelum mencetak.",
      hLogoErr: "Gambar itu tidak bisa dibuka. Pakai file PNG, JPG, SVG, atau WebP.",
      printsize: (cm, mm) => `<b>Ukuran cetak:</b> minimal <b>${cm} cm</b> lebarnya untuk dipindai dari dekat, seperti kartu nama atau press kit (sekitar ${mm} mm per modul). Patokan untuk jarak lebih jauh: lebar = jarak pindai ÷ 10, jadi spanduk yang dipindai dari 3 m butuh sekitar 30 cm.`,
      saved: (f) => `Tersimpan: ${f}.`,
    },
  };
  let ui = new URLSearchParams(location.search).get("lang") || ((navigator.language || "").toLowerCase().startsWith("id") ? "id" : "en");
  if (!U[ui]) ui = "en";
  const t = (k) => U[ui][k];

  // ------------------------------------------------------------------ state
  const S = { kind: "url", data: "", utm: { source: "", medium: "", campaign: "" }, fg: "#0a0a0a", bg: "#ffffff", ecc: "M", margin: 4,
    logo: null /* {src, w, h, img} */, logoSize: 18, logoPlate: true };
  let qr = null, payload = "", tooLong = false;

  // ------------------------------------------------------------------ helpers
  function lum(hex) {
    const n = parseInt(hex.slice(1), 16);
    const c = [(n >> 16) & 255, (n >> 8) & 255, n & 255].map((v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); });
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2];
  }
  function contrast(a, b) { const x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); }
  const effEcc = () => (S.logo ? "H" : S.ecc);

  // What the code encodes: for links, add https:// to bare domains and append UTM tags.
  function buildPayload() {
    const raw = S.data.trim();
    if (!raw) return { text: "", added: false };
    if (S.kind !== "url") return { text: S.data.replace(/\s+$/, ""), added: false };
    let url = raw, added = false;
    if (!/^[a-z][a-z0-9+.-]*:/i.test(url) && /^[^\s/]+\.[^\s/]{2,}/.test(url)) { url = "https://" + url; added = true; }
    const tags = Object.entries(S.utm).filter(([, v]) => v.trim());
    if (tags.length && /^https?:\/\//i.test(url)) {
      try {
        const u = new URL(url);
        tags.forEach(([k, v]) => u.searchParams.set("utm_" + k, v.trim()));
        url = u.toString();
      } catch (e) { /* leave the link as typed */ }
    }
    return { text: url, added };
  }

  // One SVG path of the dark modules, merged into horizontal runs.
  function modulePath(code, m) {
    let d = "";
    for (let y = 0; y < code.size; y++) {
      for (let x = 0; x < code.size; x++) {
        if (!code.getModule(x, y)) continue;
        let w = 1;
        while (x + w < code.size && code.getModule(x + w, y)) w++;
        d += `M${x + m} ${y + m}h${w}v1h-${w}z`;
        x += w - 1;
      }
    }
    return d;
  }

  // The logo box, in modules: a square centred on the code, logoSize % of the code width (not counting the quiet zone).
  function logoBox(code, m) {
    const side = Math.max(3, Math.round(code.size * S.logoSize / 100));
    const s = side % 2 === code.size % 2 ? side : side + 1;  // keep it centred on whole modules
    const o = m + (code.size - s) / 2;
    return { x: o, y: o, s };
  }
  function fit(box, w, h, pad) {
    const inner = box.s - pad * 2, r = Math.min(inner / w, inner / h);
    return { w: w * r, h: h * r, x: box.x + (box.s - w * r) / 2, y: box.y + (box.s - h * r) / 2 };
  }

  function svgString(code) {
    const m = S.margin, n = code.size + m * 2;
    let logo = "";
    if (S.logo) {
      const b = logoBox(code, m), f = fit(b, S.logo.w, S.logo.h, S.logoPlate ? b.s * 0.1 : 0);
      if (S.logoPlate) logo += `<rect x="${b.x}" y="${b.y}" width="${b.s}" height="${b.s}" rx="${(b.s * 0.12).toFixed(2)}" fill="${S.bg}"/>`;
      logo += `<image href="${esc(S.logo.src)}" x="${f.x.toFixed(3)}" y="${f.y.toFixed(3)}" width="${f.w.toFixed(3)}" height="${f.h.toFixed(3)}" preserveAspectRatio="xMidYMid meet"/>`;
    }
    return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${n} ${n}" width="${n * 10}" height="${n * 10}" shape-rendering="crispEdges">` +
      `<rect width="${n}" height="${n}" fill="${S.bg}"/><path d="${modulePath(code, m)}" fill="${S.fg}"/>${logo}</svg>`;
  }

  function pngBlob(code, px) {
    return new Promise((resolve) => {
      const m = S.margin, n = code.size + m * 2, unit = px / n;
      const c = document.createElement("canvas");
      c.width = c.height = px;
      const g = c.getContext("2d");
      g.fillStyle = S.bg; g.fillRect(0, 0, px, px);
      g.fillStyle = S.fg;
      const edge = (v) => Math.round(v * unit);
      for (let y = 0; y < code.size; y++) for (let x = 0; x < code.size; x++) {
        if (code.getModule(x, y)) g.fillRect(edge(x + m), edge(y + m), edge(x + m + 1) - edge(x + m), edge(y + m + 1) - edge(y + m));
      }
      if (S.logo) {
        const b = logoBox(code, m), f = fit(b, S.logo.w, S.logo.h, S.logoPlate ? b.s * 0.1 : 0);
        if (S.logoPlate) {
          g.fillStyle = S.bg; g.beginPath();
          g.roundRect(b.x * unit, b.y * unit, b.s * unit, b.s * unit, b.s * 0.12 * unit); g.fill();
        }
        g.imageSmoothingQuality = "high";
        g.drawImage(S.logo.img, f.x * unit, f.y * unit, f.w * unit, f.h * unit);
      }
      c.toBlob(resolve, "image/png");
    });
  }

  function fileBase() {
    let s = payload;
    try { if (S.kind === "url") { const u = new URL(payload); s = u.hostname.replace(/^www\./, "") + u.pathname; } } catch (e) { /* plain text */ }
    s = s.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "").slice(0, 40).replace(/-+$/, "");
    return "qr-" + (s || "code");
  }
  function download(name, blob) {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = name;
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 4000);
    $("#status").textContent = t("saved")(name);
  }

  // ------------------------------------------------------------------ render
  function render() {
    const p = buildPayload();
    payload = p.text;
    qr = null; tooLong = false;
    if (payload) {
      try { qr = Q.encodeText(payload, ECC[effEcc()]); } catch (e) { tooLong = true; }
    }
    // the final link, shown when it differs from what was typed
    const fin = $("#final");
    if (S.kind === "url" && payload && (p.added || payload !== S.data.trim())) {
      fin.innerHTML = esc(t("encodes")()) + `<code>${esc(payload)}</code>` + (p.added ? ` (${esc(t("added"))})` : "");
    } else fin.textContent = "";

    const stage = $("#stage");
    if (qr) {
      stage.innerHTML = svgString(qr);
      stage.setAttribute("aria-label", t("previewLabel")(payload));
      $("#meta").textContent = t("meta")(qr.version, qr.size, effEcc());
      const n = qr.size + S.margin * 2, mm = qr.version > 6 ? 0.5 : 0.4;
      $("#printsize").innerHTML = t("printsize")((Math.max(2, n * mm / 10)).toFixed(1).replace(".", ui === "id" ? "," : "."), String(mm).replace(".", ui === "id" ? "," : "."));
    } else {
      stage.innerHTML = `<p class="ph">${esc(t("empty"))}</p>`;
      stage.setAttribute("aria-label", t("empty"));
      $("#meta").textContent = ""; $("#printsize").innerHTML = "";
    }
    $("#dlPng").disabled = $("#dlSvg").disabled = !qr;

    // colours
    const r = contrast(S.fg, S.bg), rs = (Math.floor(r * 10) / 10).toFixed(1);
    $("#ratio").innerHTML = t("ratio")(ui === "id" ? rs.replace(".", ",") : rs) + esc(r < 3 ? t("ratioLow") : r < 4.5 ? t("ratioMid") : t("ratioGood"));
    $("#fgHex").textContent = S.fg.toUpperCase(); $("#bgHex").textContent = S.bg.toUpperCase();

    // checks
    const H = [];
    if (tooLong) H.push(["bad", t("hTooLong")]);
    if (r < 3) H.push(["bad", t("hBadContrast")]); else if (r < 4.5) H.push(["", t("hMidContrast")]);
    if (lum(S.fg) > lum(S.bg) && r >= 3) H.push(["", t("hInverted")]);
    if (S.margin < 4) H.push(["", t("hMargin")]);
    if (qr && qr.version > 10) H.push(["", t("hDense")(qr.version)]);
    if (S.kind === "url" && /^http:\/\//i.test(payload)) H.push(["", t("hHttp")]);
    if (S.kind === "url" && /\s/.test(S.data.trim())) H.push(["", t("hSpace")]);
    if (S.logo && S.ecc !== "H") H.push(["ok", t("hLogoEcc")]);
    if (qr && !H.some(([k]) => k === "bad")) H.push(["ok", t("hScan")]);
    $("#hints").innerHTML = H.map(([k, s]) => `<li class="hint ${k}">${esc(s)}</li>`).join("");

    // ECC buttons: a logo forces H
    $$("#ecc input").forEach((i) => { i.disabled = !!S.logo && i.value !== "H"; i.checked = i.value === effEcc(); });
  }

  function applyUi() {
    document.documentElement.lang = ui;
    $$("[data-i]").forEach((el) => { const v = U[ui][el.dataset.i]; if (typeof v === "string") el.textContent = v; });
    $$("[data-i-ph]").forEach((el) => { el.placeholder = U[ui][el.dataset.iPh]; });
    $$("[data-ui-lang]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.uiLang === ui)));
    const pre = ui === "id" ? "/id" : "";
    const hrefs = { home: `${SITE}${pre}/`, tools: `${SITE}${pre}/tools/`, work: `${SITE}${pre}/#work`, guides: `${SITE}${pre}/guides/`, contact: `${SITE}${pre}/#contact` };
    $$("[data-href]").forEach((a) => { a.href = hrefs[a.dataset.href]; });
    $("#guideLink").href = ui === "id" ? `${SITE}/id/guides/cara-membuat-qr-code-untuk-press-kit-dan-acara/` : `${SITE}/guides/how-to-make-a-qr-code-for-press-kits-and-events/`;
    document.title = t("title");
    kindText();
    render();
  }
  function kindText() {
    const url = S.kind === "url";
    $("#dataLabel").textContent = t(url ? "dataUrl" : "dataText");
    $("#data").placeholder = t(url ? "dataUrlPh" : "dataTextPh");
    $("#data").spellcheck = !url;
    $("#utmBox").hidden = !url;
  }

  // ------------------------------------------------------------------ events
  $$("input[name=kind]").forEach((i) => i.addEventListener("change", () => { S.kind = i.value; kindText(); render(); }));
  $("#data").addEventListener("input", (e) => { S.data = e.target.value; render(); });
  ["source", "medium", "campaign"].forEach((k) => $("#utm-" + k).addEventListener("input", (e) => { S.utm[k] = e.target.value; render(); }));
  $("#fg").addEventListener("input", (e) => { S.fg = e.target.value; render(); });
  $("#bg").addEventListener("input", (e) => { S.bg = e.target.value; render(); });
  $("#swap").addEventListener("click", () => { [S.fg, S.bg] = [S.bg, S.fg]; $("#fg").value = S.fg; $("#bg").value = S.bg; render(); });
  $("#resetColors").addEventListener("click", () => { S.fg = "#0a0a0a"; S.bg = "#ffffff"; $("#fg").value = S.fg; $("#bg").value = S.bg; render(); });
  $$("#ecc input").forEach((i) => i.addEventListener("change", () => { if (i.checked) { S.ecc = i.value; render(); } }));
  $("#margin").addEventListener("input", (e) => { S.margin = +e.target.value; $("#marginOut").textContent = S.margin; render(); });
  $("#logoSize").addEventListener("input", (e) => { S.logoSize = +e.target.value; $("#logoSizeOut").textContent = S.logoSize + "%"; render(); });
  $("#logoPlate").addEventListener("change", (e) => { S.logoPlate = e.target.checked; render(); });

  function setLogo(logo) {
    S.logo = logo;
    $("#logoThumb").hidden = $("#logoRemove").hidden = !logo;
    if (logo) $("#logoThumb").src = logo.src; else $("#logoThumb").removeAttribute("src");
    $("#logoSize").disabled = $("#logoPlate").disabled = !logo;
    render();
  }
  $("#logo").addEventListener("change", (e) => {
    const f = e.target.files && e.target.files[0];
    e.target.value = "";
    if (!f) return;
    const rd = new FileReader();
    rd.onload = () => {
      const img = new Image();
      img.onload = () => setLogo({ src: rd.result, w: img.naturalWidth || 100, h: img.naturalHeight || 100, img });
      img.onerror = () => { $("#status").textContent = t("hLogoErr"); };
      img.src = rd.result;
    };
    rd.onerror = () => { $("#status").textContent = t("hLogoErr"); };
    rd.readAsDataURL(f);
  });
  $("#logoRemove").addEventListener("click", () => setLogo(null));

  $("#dlSvg").addEventListener("click", () => {
    if (!qr) return;
    download(fileBase() + ".svg", new Blob(['<?xml version="1.0" encoding="UTF-8"?>\n' + svgString(qr) + "\n"], { type: "image/svg+xml" }));
  });
  $("#dlPng").addEventListener("click", async () => {
    if (!qr) return;
    const px = +$("#pngSize").value;
    download(`${fileBase()}-${px}.png`, await pngBlob(qr, px));
  });

  $$("[data-ui-lang]").forEach((b) => b.addEventListener("click", () => {
    ui = b.dataset.uiLang;
    const u = new URL(location.href); u.searchParams.set("lang", ui); history.replaceState(null, "", u);
    applyUi();
  }));

  // start from whatever the browser restored into the form (back/forward navigation)
  S.data = $("#data").value;
  S.kind = ($("input[name=kind]:checked") || {}).value || "url";
  S.fg = $("#fg").value; S.bg = $("#bg").value; S.margin = +$("#margin").value; $("#marginOut").textContent = S.margin;
  S.ecc = ($("#ecc input:checked") || {}).value || "M";
  applyUi();

  // for automated tests only: the current payload, SVG and PNG, without touching downloads
  window.__qr = { state: S, payload: () => payload, svg: () => (qr ? svgString(qr) : ""), png: (px) => (qr ? pngBlob(qr, px || 512) : null), version: () => qr && qr.version };
})();
