# QR Code Generator

**Make a QR code for a link or text, with your colours, error correction and an optional logo, and download PNG or SVG for print. Free, no sign-up, no watermark, no expiry, and nothing leaves your computer.**

Live at **[rizky-wicaksono.github.io/qr-code-generator](https://rizky-wicaksono.github.io/qr-code-generator/)** · Indonesian interface: [`?lang=id`](https://rizky-wicaksono.github.io/qr-code-generator/?lang=id)

Built by [Rizky Wicaksono](https://rizky-wicaksono.github.io) as part of a public experiment in *public relations engineering*.

---

## What it does

1. **Link or plain text.** For links it adds `https://` to a bare domain and shows the final link. Optional UTM fields (`utm_source`, `utm_medium`, `utm_campaign`) add campaign tags so visits from each printed item show up separately in analytics.
2. **Look.** Code and background colour, with the contrast ratio and a warning below 4.5:1 or when the code is lighter than its background. Error correction L, M, Q or H. Quiet zone 0 to 8 modules (4 is the standard).
3. **Logo.** An optional image in the middle, 10 to 24% of the code width, on a background-colour box. Error correction is forced to H while a logo is on.
4. **Checks.** Warnings for low contrast, inverted colours, a quiet zone under 4, dense codes (version above 10), `http://` links, spaces in links, and data too long for a QR code. A minimum print size is shown for the current code.
5. **Export.** PNG at 512, 1024, 2048 or 4096 px, and SVG (one path for the modules, the logo embedded as a data URL).

**It cannot scan its own output.** Scan the downloaded file with two phones, at the size you will print it, before anything goes to the printer.

## Privacy

- Everything runs in the browser tab. The page's Content Security Policy sets `connect-src 'none'`, so it cannot send anything anywhere.
- Nothing is stored. No accounts, analytics, cookies or third-party code. Fonts and the QR library are self-hosted.

## Files

```
index.html     the page and its layout CSS
app.js         interface, checks, drawing (SVG and canvas) and downloads
qrcodegen.js   Project Nayuki's QR Code generator library, compiled from qrcodegen.ts (MIT)
theme.css      shared look with rizky-wicaksono.github.io, File Shrinker and the Meeting Minutes Maker
fonts/         Manrope, self-hosted
licenses/      Manrope (OFL) and qrcodegen (MIT) licenses
```

`qrcodegen.js` is [nayuki/QR-Code-generator](https://github.com/nayuki/QR-Code-generator) `typescript-javascript/qrcodegen.ts` at commit `9a217d4`, compiled with `tsc --target es2017` and otherwise unmodified.

The folder is copied as-is into the site by `_src/build.py` (see `STATIC` in `_src/data.py`), so it is served at `/qr-code-generator/`. To try it locally, run a web server from the repository root, for example `python3 -m http.server`, and open `http://localhost:8000/qr-code-generator/`.

Guide: [How to make a QR code for a press kit or event](https://rizky-wicaksono.github.io/guides/how-to-make-a-qr-code-for-press-kits-and-events/) · [Cara membuat QR code untuk press kit atau acara](https://rizky-wicaksono.github.io/id/guides/cara-membuat-qr-code-untuk-press-kit-dan-acara/)

More tools: **[rizky-wicaksono.github.io/tools](https://rizky-wicaksono.github.io/tools/)**
