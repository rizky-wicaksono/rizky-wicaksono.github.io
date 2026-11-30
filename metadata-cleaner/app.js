/* Metadata Cleaner: page logic. Everything stays in this tab; nothing is sent anywhere.
   clean.js does the reading and cleaning; this file shows what was found, before and after, and handles downloads. */
(function () {
  "use strict";
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const esc = (s) => String(s == null ? "" : s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const SITE = "https://rizky-wicaksono.github.io";

  // ------------------------------------------------------------------ interface text
  const U = {
    en: {
      skip: "Skip to the tool", navTools: "Tools", navWork: "Work", navGuides: "PR Guides", navContact: "Contact", crumb: "← All tools",
      h1: "Metadata Cleaner",
      lead: "Before a press release, press kit or draft leaves your hands, see the names, comments and tracked changes hidden inside it, and remove them. Works with PDF and Word (.docx).",
      trust1: "Free, no sign-up", trust2: "PDF and Word (.docx)", trust3: "Files never leave your browser",
      sPick: "Choose files", dropBig: "Drop PDF or Word files here", dropSmall: "or click to choose. You can pick several at once.",
      optComments: "Remove comments and notes",
      optCommentsSub: "Word comments, and sticky notes, highlights and other markup in PDFs. Links and form fields stay.",
      optAccept: "Accept all tracked changes (Word)",
      optAcceptSub: "Deleted text is removed for good and inserted text becomes normal text. Turn this off to keep the changes but hide who made them and when.",
      sResults: "Results",
      sPrivacy: "Privacy and limits",
      priv1: "Your files are read and cleaned inside this browser tab. They are not uploaded anywhere, and nothing is saved after you close the page.",
      privWhat: "What is removed:",
      what1: "Document properties: title, author, last saved by, company, manager, dates, revision count, editing time, keywords and custom properties.",
      what2: "Comments and their authors, and tracked changes (accepted, or kept with the names hidden).",
      what3: "Template file paths, document variables and editing-session IDs in Word files.",
      what4: "XMP metadata, the file ID, attached files, application data and earlier saved versions in PDFs.",
      what5: "Camera and location data (EXIF) in JPEG photos inside the file.",
      priv2: "What it cannot see: words on the page itself, such as a client name in a header or footer, hidden (white or very small) text, and data inside PNG images or embedded charts. Old .doc files, Excel, PowerPoint and password-protected files are not supported.",
      priv3: "Always open the cleaned file and read it before you send it. If changes were accepted, check that the text says what you mean.",
      guideLead: "Why does this matter in PR? Read what a press release can say about you without a single visible word:", guideLink: "read the guide",
      foot: "Metadata Cleaner is made by Rizky Wicaksono, public relations engineer. Free to use. Your files never leave this browser.",
      footTools: "All tools", footHome: "Portfolio", footSrc: "Source on GitHub",
      title: "Remove metadata from PDF and Word files: free, nothing uploaded",
      // results
      reading: "Reading the file…", cleaning: "Cleaning…",
      thWhat: "Hidden information", thBefore: "In your file", thAfter: "Cleaned copy",
      gProps: "Document properties", gReview: "Comments and changes", gTrace: "Other traces",
      gone: "Removed", kept: "Still there",
      none: "Nothing hidden was found. The cleaned copy is still rebuilt from scratch, so you can send it with confidence.",
      found: (n, people) => `Found ${n} kind${n === 1 ? "" : "s"} of hidden information` + (people.length ? `, including ${people.length === 1 ? "the name" : "the names"} ${people.map((p) => `“${p}”`).join(", ")}.` : "."),
      allGone: "The cleaned copy has none of it left.",
      someLeft: (n) => `${n} item${n === 1 ? " is" : "s are"} kept on purpose by your settings above.`,
      dl: "Download cleaned file", dlSub: (size) => `Same file name, ${size}. Open it and read it before you send it.`,
      saved: (f) => `Saved ${f}.`,
      people: (a) => `By ${a.join(", ")}`,
      tracked: (o) => [o.ins && `${o.ins} insertion${o.ins === 1 ? "" : "s"}`, o.del && `${o.del} deletion${o.del === 1 ? "" : "s"}`, o.fmt && `${o.fmt} formatting change${o.fmt === 1 ? "" : "s"}`].filter(Boolean).join(", "),
      count: (n) => `${n}`,
      minutes: (n) => `${n} minutes`,
      versions: (n) => `${n} versions (the earlier ones can be recovered)`,
      photos: (n) => `${n} photo${n === 1 ? "" : "s"}`,
      sessions: (n) => `${n} session ID${n === 1 ? "" : "s"}`,
      attachYes: "Yes",
      xmpCount: (n) => `${n} block${n === 1 ? "" : "s"}`,
      errType: "This is not a PDF or Word (.docx) file.",
      errOle: "This looks like an old Word .doc file or a password-protected Word file. Open it in Word, save it as .docx without a password, and try again.",
      errWord: "This file could not be read as a Word document. Excel and PowerPoint files are not supported.",
      errEncrypted: "This PDF is password-protected or encrypted, so it cannot be cleaned here. Remove the protection first, then try again.",
      errPdf: "This PDF could not be read. It may be damaged.",
      errOther: "Something went wrong while cleaning this file.",
      remove: "Remove from list",
      L: {
        title: "Title", subject: "Subject", author: "Author", lastModifiedBy: "Last saved by", keywords: "Keywords", description: "Description",
        category: "Category", status: "Status", created: "Created", modified: "Last modified", lastPrinted: "Last printed", revision: "Times saved",
        identifier: "Identifier", language: "Language", version: "Version", company: "Company", manager: "Manager", template: "Template",
        editTime: "Total editing time", application: "Made with", appVersion: "App version", hyperlinkBase: "Link base", custom: "Custom property",
        creator: "Made with", producer: "Converted to PDF by", trapped: "Trapped", xmp: "XMP metadata", pieceInfo: "Application data",
        comments: "Comments", tracked: "Tracked changes", people: "Reviewer names", annots: "Comments and markup", versions: "Earlier saved versions",
        templatePath: "Template file path", docVars: "Document variables", rsids: "Editing-session IDs", photoMeta: "Photo camera or location data",
        attachments: "Attached files",
      },
    },
    id: {
      skip: "Langsung ke alat", navTools: "Tools", navWork: "Karya", navGuides: "Panduan PR", navContact: "Kontak", crumb: "← Semua tools",
      h1: "Pembersih Metadata",
      lead: "Sebelum siaran pers, press kit, atau draf keluar dari tangan Anda, lihat nama, komentar, dan lacak perubahan yang tersembunyi di dalamnya, lalu hapus. Untuk PDF dan Word (.docx).",
      trust1: "Gratis, tanpa daftar", trust2: "PDF dan Word (.docx)", trust3: "File tidak keluar dari browser",
      sPick: "Pilih file", dropBig: "Taruh file PDF atau Word di sini", dropSmall: "atau klik untuk memilih. Bisa beberapa sekaligus.",
      optComments: "Hapus komentar dan catatan",
      optCommentsSub: "Komentar di Word, serta catatan tempel, stabilo, dan coretan lain di PDF. Tautan dan isian formulir tetap ada.",
      optAccept: "Terima semua lacak perubahan (Word)",
      optAcceptSub: "Teks yang dihapus hilang permanen dan teks sisipan jadi teks biasa. Matikan untuk tetap menyimpan perubahannya, tapi tanpa nama dan waktu pembuatnya.",
      sResults: "Hasil",
      sPrivacy: "Privasi dan batasan",
      priv1: "File Anda dibaca dan dibersihkan di tab browser ini. Tidak diunggah ke mana pun, dan tidak ada yang tersimpan setelah halaman ditutup.",
      privWhat: "Yang dihapus:",
      what1: "Properti dokumen: judul, penulis, terakhir disimpan oleh, perusahaan, manajer, tanggal, jumlah revisi, lama pengeditan, kata kunci, dan properti kustom.",
      what2: "Komentar beserta penulisnya, dan lacak perubahan (diterima, atau tetap ada tanpa nama).",
      what3: "Lokasi file template, variabel dokumen, dan ID sesi edit di file Word.",
      what4: "Metadata XMP, ID file, file lampiran, data aplikasi, dan versi lama yang tersimpan di PDF.",
      what5: "Data kamera dan lokasi (EXIF) pada foto JPEG di dalam file.",
      priv2: "Yang tidak bisa dilihat: kata-kata di halaman itu sendiri, misalnya nama klien di header atau footer, teks tersembunyi (putih atau sangat kecil), dan data di dalam gambar PNG atau grafik. File .doc lama, Excel, PowerPoint, dan file berkata sandi belum didukung.",
      priv3: "Selalu buka dan baca file hasil sebelum dikirim. Kalau perubahan diterima, pastikan teksnya sesuai maksud Anda.",
      guideLead: "Kenapa ini penting dalam PR? Baca apa yang bisa dibocorkan siaran pers tanpa satu kata pun yang terlihat:", guideLink: "baca panduannya",
      foot: "Pembersih Metadata dibuat oleh Rizky Wicaksono, public relations engineer. Gratis. File Anda tidak pernah keluar dari browser ini.",
      footTools: "Semua tools", footHome: "Portofolio", footSrc: "Kode sumber di GitHub",
      title: "Hapus metadata dari file PDF dan Word: gratis, tidak diunggah",
      reading: "Membaca file…", cleaning: "Membersihkan…",
      thWhat: "Informasi tersembunyi", thBefore: "Di file Anda", thAfter: "Salinan bersih",
      gProps: "Properti dokumen", gReview: "Komentar dan perubahan", gTrace: "Jejak lain",
      gone: "Dihapus", kept: "Masih ada",
      none: "Tidak ada informasi tersembunyi. Salinan bersih tetap disusun ulang dari awal, jadi aman dikirim.",
      found: (n, people) => `Ditemukan ${n} jenis informasi tersembunyi` + (people.length ? `, termasuk nama ${people.map((p) => `“${p}”`).join(", ")}.` : "."),
      allGone: "Di salinan bersih, semuanya sudah hilang.",
      someLeft: (n) => `${n} hal sengaja dibiarkan sesuai pengaturan di atas.`,
      dl: "Unduh file bersih", dlSub: (size) => `Nama file sama, ${size}. Buka dan baca dulu sebelum dikirim.`,
      saved: (f) => `${f} tersimpan.`,
      people: (a) => `Oleh ${a.join(", ")}`,
      tracked: (o) => [o.ins && `${o.ins} sisipan`, o.del && `${o.del} hapusan`, o.fmt && `${o.fmt} perubahan format`].filter(Boolean).join(", "),
      count: (n) => `${n}`,
      minutes: (n) => `${n} menit`,
      versions: (n) => `${n} versi (versi lama bisa dipulihkan)`,
      photos: (n) => `${n} foto`,
      sessions: (n) => `${n} ID sesi`,
      attachYes: "Ada",
      xmpCount: (n) => `${n} blok`,
      errType: "Ini bukan file PDF atau Word (.docx).",
      errOle: "Sepertinya ini file Word .doc lama atau file Word berkata sandi. Buka di Word, simpan sebagai .docx tanpa kata sandi, lalu coba lagi.",
      errWord: "File ini tidak bisa dibaca sebagai dokumen Word. File Excel dan PowerPoint belum didukung.",
      errEncrypted: "PDF ini berkata sandi atau terenkripsi, jadi tidak bisa dibersihkan di sini. Lepas proteksinya dulu, lalu coba lagi.",
      errPdf: "PDF ini tidak bisa dibaca. Mungkin filenya rusak.",
      errOther: "Ada yang salah saat membersihkan file ini.",
      remove: "Hapus dari daftar",
      L: {
        title: "Judul", subject: "Subjek", author: "Penulis", lastModifiedBy: "Terakhir disimpan oleh", keywords: "Kata kunci", description: "Deskripsi",
        category: "Kategori", status: "Status", created: "Dibuat", modified: "Terakhir diubah", lastPrinted: "Terakhir dicetak", revision: "Berapa kali disimpan",
        identifier: "Pengenal", language: "Bahasa", version: "Versi", company: "Perusahaan", manager: "Manajer", template: "Template",
        editTime: "Total waktu edit", application: "Dibuat dengan", appVersion: "Versi aplikasi", hyperlinkBase: "Dasar tautan", custom: "Properti kustom",
        creator: "Dibuat dengan", producer: "Diubah ke PDF oleh", trapped: "Trapped", xmp: "Metadata XMP", pieceInfo: "Data aplikasi",
        comments: "Komentar", tracked: "Lacak perubahan", people: "Nama peninjau", annots: "Komentar dan coretan", versions: "Versi lama tersimpan",
        templatePath: "Lokasi file template", docVars: "Variabel dokumen", rsids: "ID sesi edit", photoMeta: "Data kamera atau lokasi foto",
        attachments: "File lampiran",
      },
    },
  };
  let ui = new URLSearchParams(location.search).get("lang") || ((navigator.language || "").toLowerCase().startsWith("id") ? "id" : "en");
  if (!U[ui]) ui = "en";
  const t = (k) => U[ui][k];

  // ------------------------------------------------------------------ state
  const files = []; // { id, name, bytes, before, after, out, did, error, busy }
  let seq = 0;
  const opts = () => ({ comments: $("#optComments").checked, accept: $("#optAccept").checked });

  function sizeText(n) {
    if (n < 1024) return `${n} B`;
    if (n < 1024 * 1024) return `${(n / 1024).toFixed(n < 10240 ? 1 : 0)} KB`;
    return `${(n / 1048576).toFixed(1)} MB`;
  }
  function errText(e) {
    const m = (e && e.message) || "";
    return { type: t("errType"), ole: t("errOle"), "not-word": t("errWord"), encrypted: t("errEncrypted"), pdf: t("errPdf") }[m] || t("errOther");
  }

  async function process(f) {
    f.busy = "cleaning"; render();
    try {
      if (!f.before) f.before = await MetaClean.inspect(f.name, f.bytes);
      const r = await MetaClean.clean(f.name, f.bytes, opts());
      f.out = r.bytes; f.did = r.did;
      f.after = await MetaClean.inspect(f.name, f.out); // read the cleaned copy back: the "after" column is what is really in it
      f.error = null;
    } catch (e) {
      console.error(e);
      f.error = errText(e); f.out = null;
    }
    f.busy = null; render();
  }
  async function addFiles(list) {
    for (const file of list) {
      const f = { id: ++seq, name: file.name, busy: "reading" };
      files.unshift(f); render();
      try { f.bytes = new Uint8Array(await file.arrayBuffer()); }
      catch (e) { f.error = t("errOther"); f.busy = null; render(); continue; }
      await process(f);
    }
  }

  // ------------------------------------------------------------------ render
  function valueHtml(it, kind) {
    const L = U[ui];
    let v;
    switch (it.key) {
      case "tracked": v = esc(L.tracked(it)); break;
      case "editTime": v = esc(L.minutes(it.value)); break;
      case "versions": v = esc(L.versions(it.value)); break;
      case "photoMeta": v = esc(L.photos(it.value)); break;
      case "rsids": v = esc(L.sessions(it.value)); break;
      case "attachments": v = esc(L.attachYes); break;
      case "xmp": v = typeof it.value === "number" ? esc(L.xmpCount(it.value)) : esc(it.value); break;
      case "created": case "modified": case "lastPrinted": v = esc(String(it.value).replace(/^(\d{4}-\d\d-\d\d)T(\d\d:\d\d).*$/, "$1 $2")); break;
      default: v = esc(it.value);
    }
    if (it.sample && it.sample.length) v += it.sample.map((s) => ` <q>${esc(s.length > 90 ? s.slice(0, 88) + "…" : s)}</q>`).join("");
    if (it.people && it.people.length) v += `<span class="ppl">${esc(L.people(it.people))}</span>`;
    return v;
  }
  function itemKey(it) { return it.key === "custom" ? "custom:" + String(it.value).split(":")[0] : it.key; }

  function fileCard(f) {
    const L = U[ui];
    const head = `<div class="file-head"><h3>${esc(f.name)}</h3>${f.before ? `<span class="tag">${f.before.kind === "pdf" ? "PDF" : "Word"}</span>` : ""}</div>`;
    if (f.busy && !f.before) return `<article class="file" data-id="${f.id}">${head}<p class="busy">${esc(t(f.busy))}</p></article>`;
    if (f.error) return `<article class="file" data-id="${f.id}">${head}<p class="summary bad">${esc(f.error)}</p><div class="dl"><button type="button" class="btn small ghost" data-remove="${f.id}">${esc(t("remove"))}</button></div></article>`;
    const before = f.before.items;
    const afterMap = new Map((f.after ? f.after.items : []).map((it) => [itemKey(it), it]));
    const people = [...new Set(before.flatMap((it) => (it.people || []).concat(["author", "lastModifiedBy", "manager"].includes(it.key) ? [it.value] : [])))].filter((p) => p && p !== "Author");
    let summary;
    if (!before.length) summary = `<p class="summary ok">${esc(t("none"))}</p>`;
    else {
      const left = before.filter((it) => afterMap.has(itemKey(it))).length;
      summary = `<p class="summary warn">${esc(L.found(before.length, people.slice(0, 4)))}</p>` +
        (f.after ? `<p class="summary ${left ? "warn" : "ok"}" style="margin-top:-8px">${esc(left ? L.someLeft(left) : t("allGone"))}</p>` : "");
    }
    let rows = "";
    for (const [g, label] of [["props", "gProps"], ["review", "gReview"], ["trace", "gTrace"]]) {
      const its = before.filter((it) => it.group === g);
      if (!its.length) continue;
      rows += `<tr class="grp"><th colspan="3" scope="colgroup">${esc(t(label))}</th></tr>`;
      for (const it of its) {
        const a = afterMap.get(itemKey(it));
        const after = !f.after ? "…" : a ? `<span class="left">${esc(t("kept"))}</span>${a.key === "tracked" ? `<span class="ppl">${esc(L.tracked(a))}</span>` : ""}` : `<span class="gone">${esc(t("gone"))}</span>`;
        const name = it.key === "custom" ? L.L.custom : L.L[it.key] || it.key;
        rows += `<tr><th scope="row">${esc(name)}</th><td class="before">${valueHtml(it)}</td><td class="after">${after}</td></tr>`;
      }
    }
    const table = rows ? `<table class="tbl"><thead><tr><th scope="col">${esc(t("thWhat"))}</th><th scope="col">${esc(t("thBefore"))}</th><th scope="col">${esc(t("thAfter"))}</th></tr></thead><tbody>${rows}</tbody></table>` : "";
    const dl = f.out ? `<div class="dl"><button type="button" class="btn" data-dl="${f.id}">${esc(t("dl"))}</button><button type="button" class="btn small ghost" data-remove="${f.id}">${esc(t("remove"))}</button><p class="sub">${esc(L.dlSub(sizeText(f.out.length)))}</p></div>` : "";
    const busy = f.busy ? `<p class="busy">${esc(t(f.busy))}</p>` : "";
    return `<article class="file" data-id="${f.id}">${head}${summary}${table}${busy}${dl}<p class="status sub" role="status" data-status="${f.id}"></p></article>`;
  }
  function render() { $("#files").innerHTML = files.map(fileCard).join(""); }

  function download(f) {
    const type = f.before.kind === "pdf" ? "application/pdf" : "application/vnd.openxmlformats-officedocument.wordprocessingml.document";
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([f.out], { type }));
    a.download = f.name;
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 4000);
    const s = $(`[data-status="${f.id}"]`); if (s) s.textContent = U[ui].saved(f.name);
  }

  function applyUi() {
    document.documentElement.lang = ui;
    $$("[data-i]").forEach((el) => { const v = U[ui][el.dataset.i]; if (typeof v === "string") el.textContent = v; });
    $$("[data-ui-lang]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.uiLang === ui)));
    const pre = ui === "id" ? "/id" : "";
    const hrefs = { home: `${SITE}${pre}/`, tools: `${SITE}${pre}/tools/`, work: `${SITE}${pre}/#work`, guides: `${SITE}${pre}/guides/`, contact: `${SITE}${pre}/#contact` };
    $$("[data-href]").forEach((a) => { a.href = hrefs[a.dataset.href]; });
    $("#guideLink").href = ui === "id" ? `${SITE}/id/guides/cara-menghapus-metadata-tersembunyi-sebelum-mengirim-siaran-pers/` : `${SITE}/guides/how-to-remove-hidden-metadata-before-sending-a-press-release/`;
    document.title = t("title");
    render();
  }

  // ------------------------------------------------------------------ events
  $("#pick").addEventListener("change", (e) => { const l = [...e.target.files]; e.target.value = ""; addFiles(l); });
  const drop = $("#drop");
  ["dragenter", "dragover"].forEach((n) => drop.addEventListener(n, (e) => { e.preventDefault(); drop.classList.add("over"); }));
  ["dragleave", "drop"].forEach((n) => drop.addEventListener(n, () => drop.classList.remove("over")));
  drop.addEventListener("drop", (e) => { e.preventDefault(); addFiles([...e.dataTransfer.files]); });
  // dropping a file anywhere else should not make the browser open it
  window.addEventListener("dragover", (e) => e.preventDefault());
  window.addEventListener("drop", (e) => e.preventDefault());
  ["#optComments", "#optAccept"].forEach((s) => $(s).addEventListener("change", () => files.forEach((f) => { if (f.bytes && !f.error) process(f); })));
  $("#files").addEventListener("click", (e) => {
    const d = e.target.closest("[data-dl]"), r = e.target.closest("[data-remove]");
    if (d) { const f = files.find((x) => x.id === +d.dataset.dl); if (f && f.out) download(f); }
    if (r) { const i = files.findIndex((x) => x.id === +r.dataset.remove); if (i >= 0) { files.splice(i, 1); render(); } }
  });
  $$("[data-ui-lang]").forEach((b) => b.addEventListener("click", () => {
    ui = b.dataset.uiLang;
    const u = new URL(location.href); u.searchParams.set("lang", ui); history.replaceState(null, "", u);
    applyUi();
  }));
  applyUi();

  // for automated tests only
  window.__mc = { files, add: (name, bytes) => { const f = { id: ++seq, name, bytes }; files.unshift(f); return process(f); } };
})();
