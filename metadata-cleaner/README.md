# Metadata Cleaner

**See and remove the hidden information in PDF and Word (.docx) files: author and company names, comments, tracked changes, dates, template paths, photo location data and earlier saved versions. Free, no sign-up, and nothing leaves your computer.**

Live at **[rizky-wicaksono.github.io/metadata-cleaner](https://rizky-wicaksono.github.io/metadata-cleaner/)** · Indonesian interface: [`?lang=id`](https://rizky-wicaksono.github.io/metadata-cleaner/?lang=id)

Built by [Rizky Wicaksono](https://rizky-wicaksono.github.io) as part of a public experiment in *public relations engineering*. Press releases, press kits and drafts go to journalists and clients all day, and the file often says more than the page: who wrote it, which client it was for, what legal deleted, and what the agency said in a comment.

---

## What it does

Drop one or more files. For each one the page lists what it found, cleans a copy, then **reads the cleaned copy back** so the "after" column shows what is really left in it.

**Word (.docx)**
- Empties `docProps/core.xml` and `docProps/app.xml` (title, author, last saved by, company, manager, dates, revision count, editing time, template name) and removes `docProps/custom.xml` and `customXml/`.
- Removes comments (`comments*.xml`, `people.xml`, and the comment anchors in the text). Optional.
- Accepts all tracked changes (deleted text and deleted rows go, inserted text is unwrapped, formatting-change records are dropped). With that option off, changes stay but their author is set to "Author" and dates are removed.
- Removes the attached template path (often `C:\Users\<name>\...`), document variables and `w:rsid*` editing-session IDs.
- Strips EXIF/XMP/IPTC segments from JPEG photos in `word/media/`.
- Rewrites the ZIP with fixed 1980-01-01 timestamps. Unchanged parts are copied byte for byte.

**PDF**
- Removes the document information dictionary, the file `/ID`, every `/Metadata` (XMP) stream, `/PieceInfo` application data and embedded file attachments.
- Removes comment and markup annotations (sticky notes, highlights, ink, stamps, etc.). Links and form widgets stay. Optional.
- Strips EXIF/XMP/IPTC from JPEG images.
- Drops every object no longer reachable from the document catalog and rewrites the file once, so earlier incremental-save versions (and their old metadata) are gone.

**It does not** read the visible text (a client name in a footer stays), hidden white or tiny text, PNG metadata, or embedded charts. Old `.doc`, Excel, PowerPoint and password-protected files are refused with a message.

## Privacy

- Everything runs in the browser tab. The page's Content Security Policy sets `connect-src 'none'`, so it cannot send anything anywhere.
- Nothing is stored. No accounts, analytics, cookies or third-party code. Fonts and pdf-lib are self-hosted.

## Files

```
index.html      the page and its layout CSS
app.js          interface (EN/ID), results table and downloads
clean.js        inspect() and clean() for PDF and .docx, a small ZIP reader/writer, JPEG metadata stripping
pdf-lib.min.js  pdf-lib 1.17.1 (MIT), same build as File Shrinker
theme.css       shared look with rizky-wicaksono.github.io and the other tools
fonts/          Manrope, self-hosted
licenses/       Manrope (OFL) and pdf-lib (MIT) licenses
```

ZIP reading and writing use the browser's built-in `DecompressionStream` / `CompressionStream` (`deflate-raw`), so it needs a browser from 2023 or later.

The folder is copied as-is into the site by `_src/build.py` (see `STATIC` in `_src/data.py`), so it is served at `/metadata-cleaner/`. To try it locally, run a web server from the repository root, for example `python3 -m http.server`, and open `http://localhost:8000/metadata-cleaner/`.

More tools: **[rizky-wicaksono.github.io/tools](https://rizky-wicaksono.github.io/tools/)**
