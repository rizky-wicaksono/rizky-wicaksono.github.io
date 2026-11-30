/* Metadata Cleaner: reading and cleaning. No interface code here, and nothing is sent anywhere.
   inspect(file) lists the hidden information in a PDF or Word (.docx) file.
   clean(file, opts) returns a cleaned copy as bytes, plus a list of what it changed.
   PDF work uses pdf-lib (pdf-lib.min.js, MIT). Word files are ZIP archives of XML: the small ZIP reader and writer
   below use the browser's own DecompressionStream / CompressionStream, and the XML is edited with DOMParser. */
(function (root) {
  "use strict";

  // ================================================================== small helpers
  const td = new TextDecoder("utf-8");
  const te = new TextEncoder();
  const kindOf = (name, bytes) => {
    if (bytes[0] === 0x25 && bytes[1] === 0x50 && bytes[2] === 0x44 && bytes[3] === 0x46) return "pdf"; // %PDF
    if (bytes[0] === 0x50 && bytes[1] === 0x4b) return "docx"; // PK: a ZIP archive, as Word files are
    if (bytes[0] === 0xd0 && bytes[1] === 0xcf && bytes[2] === 0x11 && bytes[3] === 0xe0) return "ole"; // old .doc, or a password-protected Word file
    return null;
  };
  const CRC_TABLE = (() => {
    const t = new Uint32Array(256);
    for (let n = 0; n < 256; n++) { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; t[n] = c >>> 0; }
    return t;
  })();
  function crc32(b) { let c = 0xffffffff; for (let i = 0; i < b.length; i++) c = CRC_TABLE[(c ^ b[i]) & 0xff] ^ (c >>> 8); return (c ^ 0xffffffff) >>> 0; }
  async function pipe(bytes, stream) { return new Uint8Array(await new Response(new Blob([bytes]).stream().pipeThrough(stream)).arrayBuffer()); }
  const inflate = (b) => pipe(b, new DecompressionStream("deflate-raw"));
  const deflate = (b) => pipe(b, new CompressionStream("deflate-raw"));

  // ================================================================== JPEG: drop camera / location data
  // Removes APP1 (Exif, XMP) and APP13 (Photoshop IPTC) segments. Pixels are untouched.
  function jpegMeta(b) {
    if (!(b[0] === 0xff && b[1] === 0xd8)) return 0;
    let i = 2, n = 0;
    while (i + 4 <= b.length && b[i] === 0xff) {
      const m = b[i + 1];
      if (m === 0xda || m === 0xd9) break; // start of scan: metadata comes before it
      const len = (b[i + 2] << 8) | b[i + 3];
      if (m === 0xe1 || m === 0xed) n++;
      i += 2 + len;
    }
    return n;
  }
  function jpegStrip(b) {
    if (!jpegMeta(b)) return b;
    const parts = [b.subarray(0, 2)];
    let i = 2;
    while (i + 4 <= b.length && b[i] === 0xff) {
      const m = b[i + 1];
      if (m === 0xda || m === 0xd9) break;
      const len = (b[i + 2] << 8) | b[i + 3];
      if (m !== 0xe1 && m !== 0xed) parts.push(b.subarray(i, i + 2 + len));
      i += 2 + len;
    }
    parts.push(b.subarray(i));
    const out = new Uint8Array(parts.reduce((s, p) => s + p.length, 0));
    let o = 0; for (const p of parts) { out.set(p, o); o += p.length; }
    return out;
  }

  // ================================================================== ZIP (enough for Office files)
  function readZip(buf) {
    const dv = new DataView(buf.buffer, buf.byteOffset, buf.byteLength);
    let eocd = -1;
    for (let i = buf.length - 22; i >= Math.max(0, buf.length - 65557); i--) if (dv.getUint32(i, true) === 0x06054b50) { eocd = i; break; }
    if (eocd < 0) throw new Error("zip");
    const count = dv.getUint16(eocd + 10, true);
    let p = dv.getUint32(eocd + 16, true);
    if (p === 0xffffffff) throw new Error("zip64");
    const entries = [];
    for (let k = 0; k < count; k++) {
      if (dv.getUint32(p, true) !== 0x02014b50) throw new Error("zip");
      const flags = dv.getUint16(p + 8, true), method = dv.getUint16(p + 10, true), crc = dv.getUint32(p + 16, true);
      const csize = dv.getUint32(p + 20, true), usize = dv.getUint32(p + 24, true);
      const nlen = dv.getUint16(p + 28, true), xlen = dv.getUint16(p + 30, true), clen = dv.getUint16(p + 32, true);
      const off = dv.getUint32(p + 42, true);
      const name = td.decode(buf.subarray(p + 46, p + 46 + nlen));
      const lnlen = dv.getUint16(off + 26, true), lxlen = dv.getUint16(off + 28, true);
      const start = off + 30 + lnlen + lxlen;
      entries.push({ name, flags, method, crc, usize, raw: buf.subarray(start, start + csize) });
      p += 46 + nlen + xlen + clen;
    }
    return entries;
  }
  async function entryBytes(e) {
    if (e.data) return e.data;
    if (e.method === 0) return e.raw;
    if (e.method === 8) return inflate(e.raw);
    throw new Error("zip-method");
  }
  // Writes every entry with a fixed 1980-01-01 timestamp, so the archive itself carries no edit times.
  async function writeZip(entries) {
    const chunks = [], central = [];
    let off = 0;
    for (const e of entries) {
      let raw = e.raw, method = e.method, crc = e.crc, usize = e.usize;
      if (e.data) { usize = e.data.length; crc = crc32(e.data); raw = await deflate(e.data); method = 8; }
      const name = te.encode(e.name);
      const h = new DataView(new ArrayBuffer(30));
      h.setUint32(0, 0x04034b50, true); h.setUint16(4, 20, true); h.setUint16(6, 0x0800, true); h.setUint16(8, method, true);
      h.setUint16(10, 0, true); h.setUint16(12, 0x21, true); h.setUint32(14, crc, true);
      h.setUint32(18, raw.length, true); h.setUint32(22, usize, true); h.setUint16(26, name.length, true); h.setUint16(28, 0, true);
      const c = new DataView(new ArrayBuffer(46));
      c.setUint32(0, 0x02014b50, true); c.setUint16(4, 20, true); c.setUint16(6, 20, true); c.setUint16(8, 0x0800, true);
      c.setUint16(10, method, true); c.setUint16(12, 0, true); c.setUint16(14, 0x21, true); c.setUint32(16, crc, true);
      c.setUint32(20, raw.length, true); c.setUint32(24, usize, true); c.setUint16(28, name.length, true); c.setUint32(42, off, true);
      chunks.push(new Uint8Array(h.buffer), name, raw);
      central.push(new Uint8Array(c.buffer), name);
      off += 30 + name.length + raw.length;
    }
    const csize = central.reduce((s, x) => s + x.length, 0);
    const end = new DataView(new ArrayBuffer(22));
    end.setUint32(0, 0x06054b50, true); end.setUint16(8, entries.length, true); end.setUint16(10, entries.length, true);
    end.setUint32(12, csize, true); end.setUint32(16, off, true);
    return new Blob([...chunks, ...central, new Uint8Array(end.buffer)]);
  }

  // ================================================================== Word (.docx)
  const W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main";
  const XML_DECL = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\r\n';
  const parseXml = (bytes) => {
    const d = new DOMParser().parseFromString(td.decode(bytes), "application/xml");
    if (d.getElementsByTagName("parsererror").length) throw new Error("xml");
    return d;
  };
  // some browsers keep the original <?xml ...?> line when serializing, others drop it: always write exactly one
  const xmlBytes = (doc) => te.encode(XML_DECL + new XMLSerializer().serializeToString(doc).replace(/^\s*<\?xml[^>]*\?>\s*/, ""));
  const kids = (el) => [...el.children];
  const byLocal = (doc, name) => [...doc.getElementsByTagNameNS("*", name)];
  const byW = (doc, name) => [...doc.getElementsByTagNameNS(W, name)];
  const text = (el) => (el.textContent || "").trim();
  // story parts: the places where document text, comments marks and tracked changes live
  const STORY = /^word\/(document|header\d*|footer\d*|footnotes|endnotes|comments)\.xml$/;
  const COMMENT_PARTS = /^word\/(comments|commentsExtended|commentsIds|commentsExtensible|people)\.xml$/;
  // tracked-change markers that only record the old formatting: accept = remove the marker
  const PROP_CHANGES = ["rPrChange", "pPrChange", "sectPrChange", "tblPrChange", "trPrChange", "tcPrChange", "tblGridChange", "tblPrExChange", "numberingChange"];
  const REV_MARKS = ["moveFromRangeStart", "moveFromRangeEnd", "moveToRangeStart", "moveToRangeEnd", "customXmlInsRangeStart", "customXmlInsRangeEnd", "customXmlDelRangeStart", "customXmlDelRangeEnd", "customXmlMoveFromRangeStart", "customXmlMoveFromRangeEnd", "customXmlMoveToRangeStart", "customXmlMoveToRangeEnd"];

  const CORE_LABELS = {
    title: "title", subject: "subject", creator: "author", lastModifiedBy: "lastModifiedBy", keywords: "keywords",
    description: "description", category: "category", contentStatus: "status", created: "created", modified: "modified",
    lastPrinted: "lastPrinted", revision: "revision", identifier: "identifier", language: "language", version: "version",
  };
  const APP_LABELS = { Company: "company", Manager: "manager", Template: "template", TotalTime: "editTime", Application: "application", AppVersion: "appVersion", HyperlinkBase: "hyperlinkBase" };

  async function docxRead(bytes) {
    const entries = readZip(bytes);
    const map = new Map(entries.map((e) => [e.name, e]));
    if (!map.has("word/document.xml")) throw new Error("not-word");
    return { entries, map };
  }

  async function docxInspect(bytes) {
    const { entries, map } = await docxRead(bytes);
    const items = [];
    const add = (key, value, extra) => items.push(Object.assign({ key, value }, extra || {}));
    const get = async (n) => (map.has(n) ? parseXml(await entryBytes(map.get(n))) : null);

    const core = await get("docProps/core.xml");
    if (core) for (const el of kids(core.documentElement)) {
      const v = text(el);
      if (v) add(CORE_LABELS[el.localName] || el.localName, v, { group: "props" });
    }
    const app = await get("docProps/app.xml");
    if (app) for (const el of kids(app.documentElement)) {
      const v = text(el);
      if (APP_LABELS[el.localName] && v && !(el.localName === "TotalTime" && v === "0")) add(APP_LABELS[el.localName], v, { group: "props" });
    }
    const custom = await get("docProps/custom.xml");
    if (custom) for (const el of kids(custom.documentElement)) add("custom", `${el.getAttribute("name")}: ${text(el)}`, { group: "props" });

    // comments
    const comments = await get("word/comments.xml");
    const cs = comments ? byLocal(comments, "comment") : [];
    if (cs.length) {
      const who = [...new Set(cs.map((c) => c.getAttributeNS(W, "author")).filter(Boolean))];
      add("comments", cs.length, { group: "review", people: who, sample: cs.slice(0, 3).map(text).filter(Boolean) });
    }
    // tracked changes and people across all story parts
    let ins = 0, del = 0, fmt = 0;
    const authors = new Set();
    for (const e of entries) {
      if (!STORY.test(e.name) || e.name === "word/comments.xml") continue;
      const d = parseXml(await entryBytes(e));
      ins += byW(d, "ins").length + byW(d, "moveTo").length;
      del += byW(d, "del").length + byW(d, "moveFrom").length;
      fmt += PROP_CHANGES.reduce((s, n) => s + byW(d, n).length, 0);
      for (const n of ["ins", "del", "moveTo", "moveFrom", ...PROP_CHANGES]) for (const el of byW(d, n)) { const a = el.getAttributeNS(W, "author"); if (a) authors.add(a); }
    }
    if (ins + del + fmt) add("tracked", ins + del + fmt, { group: "review", people: [...authors], ins, del, fmt });
    const people = await get("word/people.xml");
    if (people) {
      const names = byLocal(people, "person").map((p) => p.getAttributeNS(p.namespaceURI, "author") || p.getAttribute("w15:author")).filter(Boolean);
      if (names.length) add("people", names.join(", "), { group: "review" });
    }
    // template path, which often holds a user name (C:\Users\name\...)
    const srels = map.get("word/_rels/settings.xml.rels");
    if (srels) {
      const r = parseXml(await entryBytes(srels));
      for (const rel of byLocal(r, "Relationship")) if (/attachedTemplate$/.test(rel.getAttribute("Type") || "")) add("templatePath", rel.getAttribute("Target"), { group: "props" });
    }
    const settings = await get("word/settings.xml");
    if (settings) {
      const vars = byLocal(settings, "docVar");
      if (vars.length) add("docVars", vars.map((v) => v.getAttributeNS(W, "name")).join(", "), { group: "props" });
      const rs = byLocal(settings, "rsid").length;
      if (rs) add("rsids", rs, { group: "trace" });
    }
    // photos with camera or location data
    let photos = 0;
    for (const e of entries) if (/^word\/media\/.+\.(jpe?g)$/i.test(e.name) && jpegMeta(await entryBytes(e))) photos++;
    if (photos) add("photoMeta", photos, { group: "trace" });
    return { kind: "docx", items };
  }

  async function docxClean(bytes, opts) {
    const { entries, map } = await docxRead(bytes);
    const removeParts = new Set();
    const did = [];
    const setXml = (e, doc) => { e.data = xmlBytes(doc); };

    // 1. document properties: empty core and app, drop custom
    if (map.has("docProps/core.xml")) {
      const d = parseXml(await entryBytes(map.get("docProps/core.xml")));
      kids(d.documentElement).forEach((el) => el.remove());
      setXml(map.get("docProps/core.xml"), d);
    }
    if (map.has("docProps/app.xml")) {
      const d = parseXml(await entryBytes(map.get("docProps/app.xml")));
      kids(d.documentElement).forEach((el) => el.remove());
      setXml(map.get("docProps/app.xml"), d);
    }
    if (map.has("docProps/custom.xml")) removeParts.add("docProps/custom.xml");
    for (const e of entries) if (/^customXml\//.test(e.name)) removeParts.add(e.name); // data bound to content controls / SharePoint properties
    did.push("props");

    // 2. comments
    if (opts.comments) for (const e of entries) if (COMMENT_PARTS.test(e.name)) removeParts.add(e.name);

    // 3. story parts: comment anchors, tracked changes, revision ids
    for (const e of entries) {
      if (!STORY.test(e.name) || removeParts.has(e.name)) continue;
      const d = parseXml(await entryBytes(e));
      if (opts.comments) for (const n of ["commentRangeStart", "commentRangeEnd", "commentReference"]) byW(d, n).forEach((el) => el.remove());
      if (opts.accept) {
        // deleted text and moved-away text go; inserted and moved-in text stays, unwrapped
        // a marker inside properties (rPr of a paragraph mark, trPr of a row) only flags the mark or the row
        for (const n of ["del", "moveFrom"]) byW(d, n).forEach((el) => {
          const p = el.parentNode && el.parentNode.localName;
          if (p === "trPr") { const tr = el.parentNode.parentNode; if (tr && tr.parentNode) tr.remove(); } // deleted table row
          else el.remove(); // deleted text, or a deleted paragraph mark (the paragraph is kept)
        });
        for (const n of ["ins", "moveTo"]) byW(d, n).forEach((el) => {
          const p = el.parentNode && el.parentNode.localName;
          if (p === "rPr" || p === "trPr" || p === "tcPr") el.remove();
          else el.replaceWith(...el.childNodes);
        });
        for (const n of [...PROP_CHANGES, ...REV_MARKS, "cellIns", "cellDel", "cellMerge"]) byW(d, n).forEach((el) => el.remove());
      } else {
        // changes stay, but without names or times
        for (const n of ["ins", "del", "moveTo", "moveFrom", ...PROP_CHANGES]) byW(d, n).forEach((el) => {
          if (el.hasAttributeNS(W, "author")) el.setAttributeNS(W, "w:author", "Author");
          el.removeAttributeNS(W, "date");
        });
      }
      if (!opts.comments && e.name === "word/comments.xml") byLocal(d, "comment").forEach((c) => {
        c.setAttributeNS(W, "w:author", "Author"); c.setAttributeNS(W, "w:initials", "A"); c.removeAttributeNS(W, "date");
      });
      stripRsids(d);
      setXml(e, d);
    }
    if (!opts.comments && map.has("word/people.xml")) removeParts.add("word/people.xml");
    if (opts.comments) did.push("comments");
    did.push(opts.accept ? "accepted" : "anonymised");

    // 4. settings: revision-session ids, document variables, attached template
    if (map.has("word/settings.xml")) {
      const d = parseXml(await entryBytes(map.get("word/settings.xml")));
      for (const n of ["rsids", "docVars", "attachedTemplate"]) byLocal(d, n).forEach((el) => el.remove());
      stripRsids(d);
      setXml(map.get("word/settings.xml"), d);
    }
    if (map.has("word/_rels/settings.xml.rels")) {
      const e = map.get("word/_rels/settings.xml.rels");
      const d = parseXml(await entryBytes(e));
      byLocal(d, "Relationship").forEach((r) => { if (/attachedTemplate$/.test(r.getAttribute("Type") || "")) r.remove(); });
      setXml(e, d);
    }
    for (const e of entries) if (/^word\/(styles|numbering)\.xml$/.test(e.name)) { const d = parseXml(await entryBytes(e)); stripRsids(d); setXml(e, d); }

    // 5. photos
    for (const e of entries) if (/^word\/media\/.+\.(jpe?g)$/i.test(e.name)) {
      const b = await entryBytes(e);
      if (jpegMeta(b)) { e.data = jpegStrip(b); if (!did.includes("photos")) did.push("photos"); }
    }

    // 6. drop removed parts and every pointer to them
    for (const e of entries) {
      if (!/(^|\/)_rels\/.+\.rels$/.test(e.name) && e.name !== "[Content_Types].xml") continue;
      if (removeParts.has(e.name)) continue;
      const d = parseXml(e.data || (await entryBytes(e)));
      let changed = false;
      if (e.name === "[Content_Types].xml") {
        byLocal(d, "Override").forEach((o) => { if (removeParts.has((o.getAttribute("PartName") || "").replace(/^\//, ""))) { o.remove(); changed = true; } });
      } else {
        const base = e.name.replace(/_rels\/(.+)\.rels$/, ""); // folder of the source part
        byLocal(d, "Relationship").forEach((r) => {
          if (r.getAttribute("TargetMode") === "External") return;
          if (removeParts.has(resolve(base, r.getAttribute("Target") || ""))) { r.remove(); changed = true; }
        });
      }
      if (changed) setXml(e, d);
    }
    // relationships of a removed part go too
    for (const p of [...removeParts]) { const i = p.lastIndexOf("/"); removeParts.add(`${p.slice(0, i + 1)}_rels/${p.slice(i + 1)}.rels`); }

    const kept = entries.filter((e) => !removeParts.has(e.name));
    // [Content_Types].xml must stay first
    kept.sort((a, b) => (a.name === "[Content_Types].xml" ? -1 : b.name === "[Content_Types].xml" ? 1 : 0));
    const blob = await writeZip(kept);
    return { bytes: new Uint8Array(await blob.arrayBuffer()), did };
  }
  function resolve(base, target) {
    if (target.startsWith("/")) return target.slice(1);
    const parts = (base + target).split("/");
    const out = [];
    for (const p of parts) { if (p === "..") out.pop(); else if (p && p !== ".") out.push(p); }
    return out.join("/");
  }
  function stripRsids(doc) {
    const all = doc.getElementsByTagName("*");
    for (let i = 0; i < all.length; i++) {
      const el = all[i];
      for (const a of [...el.attributes]) if (a.namespaceURI === W && /^rsid/.test(a.localName)) el.removeAttributeNode(a);
    }
  }

  // ================================================================== PDF
  const MARKUP = new Set(["Text", "FreeText", "Highlight", "Underline", "StrikeOut", "Squiggly", "Caret", "Ink", "Popup", "Square", "Circle", "Line", "Polygon", "PolyLine", "Stamp", "FileAttachment", "Sound", "Redact"]);
  const INFO_LABELS = { Title: "title", Author: "author", Subject: "subject", Keywords: "keywords", Creator: "creator", Producer: "producer", CreationDate: "created", ModDate: "modified", Trapped: "trapped" };

  function pdfText(v) {
    if (!v) return "";
    if (v.decodeText) { try { return v.decodeText(); } catch (_) { /* fall through */ } }
    return String(v);
  }
  function pdfDate(s) {
    const m = /^D:(\d{4})(\d{2})?(\d{2})?(\d{2})?(\d{2})?/.exec(s);
    return m ? `${m[1]}-${m[2] || "01"}-${m[3] || "01"}${m[4] ? ` ${m[4]}:${m[5] || "00"}` : ""}` : s;
  }
  async function pdfLoad(bytes) {
    const P = root.PDFLib;
    try { return await P.PDFDocument.load(bytes, { updateMetadata: false }); }
    catch (err) { if (err && /encrypt/i.test(err.name + err.message)) throw new Error("encrypted"); throw new Error("pdf"); }
  }
  // saved versions: each incremental save adds an %%EOF; a linearized ("fast web view") file has one extra
  function pdfVersions(bytes) {
    const s = new TextDecoder("latin1").decode(bytes);
    const n = (s.match(/%%EOF/g) || []).length;
    return Math.max(1, n - (/\/Linearized/.test(s.slice(0, 2048)) ? 1 : 0));
  }
  function forEachDict(ctx, fn) {
    const P = root.PDFLib;
    for (const [ref, obj] of ctx.enumerateIndirectObjects()) {
      if (obj instanceof P.PDFDict) fn(obj, ref);
      else if (obj instanceof P.PDFStream) fn(obj.dict, ref, obj);
    }
  }

  async function pdfInspect(bytes) {
    const P = root.PDFLib;
    const doc = await pdfLoad(bytes);
    const ctx = doc.context;
    const items = [];
    const add = (key, value, extra) => items.push(Object.assign({ key, value }, extra || {}));
    const info = ctx.lookup(ctx.trailerInfo.Info);
    if (info instanceof P.PDFDict) for (const [k, v] of info.entries()) {
      const name = k.decodeText ? k.decodeText() : k.toString().slice(1);
      let val = pdfText(ctx.lookup(v));
      if (!val) continue;
      if (name === "CreationDate" || name === "ModDate") val = pdfDate(val);
      add(INFO_LABELS[name] || "custom", INFO_LABELS[name] ? val : `${name}: ${val}`, { group: "props" });
    }
    let xmp = 0, piece = 0, photos = 0;
    let xmpNames = [];
    forEachDict(ctx, (d, ref, stream) => {
      if (d.get(P.PDFName.of("Metadata"))) xmp++;
      if (d.get(P.PDFName.of("PieceInfo"))) piece++;
      if (stream && stream instanceof P.PDFRawStream && String(d.get(P.PDFName.of("Filter"))) === "/DCTDecode" && jpegMeta(stream.contents)) photos++;
      if (stream && String(d.get(P.PDFName.of("Subtype"))) === "/XML" && String(d.get(P.PDFName.of("Type"))) === "/Metadata" && stream instanceof P.PDFRawStream && !d.get(P.PDFName.of("Filter"))) {
        const x = td.decode(stream.contents);
        for (const re of [/<dc:creator>[\s\S]*?<rdf:li[^>]*>([^<]+)</, /<xmp:CreatorTool>([^<]+)</, /<pdf:Producer>([^<]+)</, /xmp:CreatorTool="([^"]+)"/, /pdf:Producer="([^"]+)"/]) {
          const m = re.exec(x); if (m && !xmpNames.includes(m[1])) xmpNames.push(m[1]);
        }
      }
    });
    if (xmp) add("xmp", xmpNames.length ? xmpNames.join(" · ") : xmp, { group: "props", count: xmp });
    if (piece) add("pieceInfo", piece, { group: "trace" });

    // comments and markup
    let notes = 0;
    const who = new Set(), sample = [];
    for (const page of doc.getPages()) {
      const annots = page.node.Annots();
      if (!annots) continue;
      for (const a of annots.asArray()) {
        const d = ctx.lookup(a);
        if (!(d instanceof P.PDFDict)) continue;
        const sub = String(d.get(P.PDFName.of("Subtype")) || "").slice(1);
        if (!MARKUP.has(sub) || sub === "Popup") continue;
        notes++;
        const t = pdfText(ctx.lookup(d.get(P.PDFName.of("T")))); if (t) who.add(t);
        const c = pdfText(ctx.lookup(d.get(P.PDFName.of("Contents")))); if (c && sample.length < 3) sample.push(c);
      }
    }
    if (notes) add("annots", notes, { group: "review", people: [...who], sample });
    const v = pdfVersions(bytes);
    if (v > 1) add("versions", v, { group: "review" });
    const names = ctx.lookup(doc.catalog.get(P.PDFName.of("Names")));
    if (names instanceof P.PDFDict && names.get(P.PDFName.of("EmbeddedFiles"))) add("attachments", "yes", { group: "trace" });
    if (photos) add("photoMeta", photos, { group: "trace" });
    return { kind: "pdf", items };
  }

  async function pdfClean(bytes, opts) {
    const P = root.PDFLib;
    const doc = await pdfLoad(bytes);
    const ctx = doc.context;
    const did = ["props"];
    // document info, file ID and XMP / application-private data everywhere
    ctx.trailerInfo.Info = undefined;
    ctx.trailerInfo.ID = undefined;
    const photoFix = [];
    forEachDict(ctx, (d, ref, stream) => {
      d.delete(P.PDFName.of("Metadata"));
      d.delete(P.PDFName.of("PieceInfo"));
      d.delete(P.PDFName.of("LastModified"));
      if (stream && stream instanceof P.PDFRawStream && String(d.get(P.PDFName.of("Filter"))) === "/DCTDecode" && jpegMeta(stream.contents)) photoFix.push([ref, stream]);
    });
    for (const [ref, s] of photoFix) {
      const b = jpegStrip(s.contents);
      s.dict.set(P.PDFName.of("Length"), P.PDFNumber.of(b.length));
      ctx.assign(ref, P.PDFRawStream.of(s.dict, b));
    }
    if (photoFix.length) did.push("photos");
    // comments and markup annotations
    if (opts.comments) {
      for (const page of doc.getPages()) {
        const annots = page.node.Annots();
        if (!annots) continue;
        const keep = annots.asArray().filter((a) => {
          const d = ctx.lookup(a);
          return !(d instanceof P.PDFDict) || !MARKUP.has(String(d.get(P.PDFName.of("Subtype")) || "").slice(1));
        });
        if (keep.length) page.node.set(P.PDFName.of("Annots"), ctx.obj(keep));
        else page.node.delete(P.PDFName.of("Annots"));
      }
      did.push("comments");
    }
    const names = ctx.lookup(doc.catalog.get(P.PDFName.of("Names")));
    if (opts.attachments !== false && names instanceof P.PDFDict) names.delete(P.PDFName.of("EmbeddedFiles"));
    // drop everything no longer reachable from the document: old info, earlier versions, removed comments
    const seen = new Set();
    const walk = (o) => {
      if (!o) return;
      if (o instanceof P.PDFRef) { if (seen.has(o.tag)) return; seen.add(o.tag); walk(ctx.lookup(o)); }
      else if (o instanceof P.PDFDict) { for (const [, v] of o.entries()) walk(v); }
      else if (o instanceof P.PDFArray) { for (const v of o.asArray()) walk(v); }
      else if (o instanceof P.PDFStream) walk(o.dict);
    };
    walk(ctx.trailerInfo.Root);
    for (const [ref] of ctx.enumerateIndirectObjects()) if (!seen.has(ref.tag)) ctx.delete(ref);
    did.push("versions");
    const out = await doc.save({ useObjectStreams: true, updateFieldAppearances: false });
    return { bytes: out, did };
  }

  // ================================================================== public
  async function inspect(name, bytes) {
    const k = kindOf(name, bytes);
    if (k === "pdf") return pdfInspect(bytes);
    if (k === "docx") { try { return await docxInspect(bytes); } catch (e) { throw new Error("not-word"); } }
    if (k === "ole") throw new Error("ole");
    throw new Error("type");
  }
  async function clean(name, bytes, opts) {
    const k = kindOf(name, bytes);
    if (k === "pdf") return pdfClean(bytes, opts);
    if (k === "docx") return docxClean(bytes, opts);
    throw new Error("type");
  }
  root.MetaClean = { inspect, clean, kindOf, _zip: { readZip, writeZip, crc32 }, _jpeg: { jpegMeta, jpegStrip } };
})(typeof window !== "undefined" ? window : globalThis);
