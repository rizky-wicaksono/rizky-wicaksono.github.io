---
key: how-to-make-a-qr-code-for-press-kits-and-events
order: 11
title: How to make a QR code for a press kit or event, and why it is a promise you print
short: How to make a QR code for a press kit or event
desc: A printed QR code outlives the campaign. How to make one that scans, where to point it, what size to print it, and why the link behind it matters more than the pattern.
summary: 'Point the QR code at a page on a domain you control, not at a trial “dynamic QR” link or a file someone can move. Use a dark code on a light background, keep a quiet zone of four modules around it, and print it at least 2 cm wide for close scanning, or about a tenth of the scanning distance for banners. Use error correction H if you add a logo. Print the short web address under the code so people can see where it goes, and scan the final file with two phones before anything goes to the printer.'
date: '2026-12-07'
minutes: 7
tool:
  name: QR Code Generator
  url: https://rizky-wicaksono.github.io/qr-code-generator/
  kind: qr
  pitch: Make a QR code for a link or text, with your colours, error correction and an optional logo, and download PNG or SVG for print. Free, no watermark, no expiry, and nothing is uploaded.
sources:
- title: 'DENSO WAVE (inventor of the QR code): Error correction feature'
  url: https://www.qrcode.com/en/about/error_correction.html
- title: 'DENSO WAVE: Point for determining the code area (quiet zone)'
  url: https://www.qrcode.com/en/howto/code.html
- title: 'FBI Internet Crime Complaint Center: Cybercriminals tampering with QR codes to steal victim funds (2022)'
  url: https://www.ic3.gov/PSA/2022/PSA220118
- title: 'Google Analytics Help: URL builders, collect campaign data with custom URLs'
  url: https://support.google.com/analytics/answer/10917952
- title: Project Nayuki QR Code generator library (used by the tool, MIT License)
  url: https://www.nayuki.io/page/qr-code-generator-library
- title: QR Code Generator source code (GitHub)
  url: https://github.com/rizky-wicaksono/rizky-wicaksono.github.io/tree/main/qr-code-generator
steps_title: How to make a QR code for print, step by step
steps:
- title: Decide where the code should go
  text: Pick a page you control, such as <code>yourbrand.com/press</code>, rather than a file in a shared drive or a link from a trial QR service. If the page does not exist yet, make it first.
- title: Open the QR Code Generator
  text: Go to the <a href="https://rizky-wicaksono.github.io/qr-code-generator/">QR Code Generator</a> and paste the link. If you leave out <code>https://</code>, the tool adds it and shows you the final link.
- title: Add campaign tags if you want to count visits
  text: Open “Track scans with campaign tags” and fill in a source such as <code>press-kit</code> or <code>banner-hall-3</code>. Use a different source for each printed item, so you can tell them apart later.
- title: Choose colours and error correction
  text: Keep a dark code on a light background and watch the contrast line under the colours. M suits most print. Choose H for banners outdoors; the tool switches to H on its own if you add a logo.
- title: Download SVG for print, PNG for screens
  text: Send the SVG to the designer or printer, because it stays sharp at any size. Use a 1024 or 2048 px PNG for slides, emails and social posts.
- title: Scan it at the final size
  text: Print a test at the real size, or show it on screen at that size, and scan it with two different phones, one iPhone and one Android if you can. Check that it opens the right page, not just any page.
faq:
- q: Do QR codes expire?
  a: A static QR code does not. The link is written into the pattern itself, so it works for as long as the page it points to exists. Codes that “expire” are usually dynamic codes from a paid service, which point to the service’s own redirect and stop working when the subscription or trial ends.
- q: What is the difference between a static and a dynamic QR code?
  a: A static code holds your link directly. A dynamic code holds a short link on someone else’s server, which then sends people on to your page. Dynamic codes let you change the destination and count scans, but your printed material depends on that company. You can get most of the same benefit by pointing a static code at a page on your own domain and redirecting it yourself.
- q: How big should a printed QR code be?
  a: For close scanning, such as a business card or a press kit, at least about 2 cm wide. For anything further away, a common rule of thumb is a width of one tenth of the scanning distance, so a banner scanned from 3 metres needs a code about 30 cm wide. Longer links make denser codes, which need more size.
- q: Can I put a logo in the middle of a QR code?
  a: Yes, if the logo is small and the error correction is high. Level H lets a code still scan with roughly 30% of it damaged or covered. The tool switches to H when you add a logo and keeps the logo under a quarter of the code’s width. Always test it.
- q: Should I download PNG or SVG?
  a: SVG for anything printed, because it is a vector file and stays sharp at any size. PNG for screens, slides and messages.
- q: Is the QR Code Generator free, and does it add a watermark?
  a: It is free, has no watermark, no sign-up and no expiry. It runs in your browser, so your link and logo are not uploaded anywhere.
---

<h2>A QR code is a promise you print</h2>
<p>Most PR materials have a short life online and a long life on paper. A press kit sits in a journalist’s drawer for a year. A standing banner comes out again at next year’s event. A business card gets found in a wallet two jobs later. Every QR code printed on those things makes the same quiet promise: scan me and you will get somewhere useful.</p><p>That promise depends less on the black and white squares than on the link behind them. The pattern is permanent once it is printed. Whatever it points to is not.</p>

<h2>Who owns the link owns your printed materials</h2>
<p>Search for a QR code generator and many of the top results make “dynamic” codes. The code on your print does not hold your link. It holds the company’s own short link, which then forwards people to your page. That is how they can offer scan counts and let you change the destination later. It is also why, when the free trial ends or the plan lapses, the code on two thousand printed brochures can open a sign-up page instead of your press release.</p><p>Some questions worth asking before anything goes to the printer (practitioner advice, not a rule):</p><ul><li><strong>Whose domain is in the link?</strong> If it is not yours or the client’s, someone else decides whether it keeps working.</li><li><strong>Will this page still be here next year?</strong> Campaign microsites get taken down. A stable page such as <code>/press</code> or <code>/newsroom</code> that you update is safer than a page made for one launch.</li><li><strong>Can anyone move the file?</strong> A link to a PDF in a shared drive breaks the day someone tidies the folder or changes who can open it.</li></ul><p>The simple fix is a static code pointing at a page on a domain you control. If the destination has to change later, change it with a redirect on your own site. You keep the flexibility of a dynamic code without renting it.</p>

<p>[[steps]]</p>

<h2>Size, contrast and the quiet zone</h2>
<p>Phone cameras are forgiving, and print is not. Most QR codes that fail do so for one of three reasons.</p><ul><li><strong>Too little contrast.</strong> A pale grey code, or brand blue on brand navy, may look fine on a monitor and fail on matte paper under event lighting. Keep a dark code on a light background. The tool shows the contrast ratio and warns below 4.5:1.</li><li><strong>No quiet zone.</strong> The QR code standard asks for a clear margin four modules wide on every side (a module is one small square). Designers often crop it to fit a layout, or place the code against a photo. Leave the margin in.</li><li><strong>Too small for the distance.</strong> About 2 cm wide works for something held in the hand. For anything further away, a common rule of thumb is a width of one tenth of the scanning distance. A code on a backdrop scanned from 3 metres needs about 30 cm.</li></ul><p>Light codes on dark backgrounds are a special case. Recent iPhone and Android cameras usually read them, but many older scanner apps do not. If a dark background is part of the design, put the code on a light box.</p>

<h2>Error correction, logos and why denser is worse</h2>
<p>Every QR code carries spare data so it can still be read when part of it is dirty, torn or covered. There are four levels: L recovers about 7%, M about 15%, Q about 25% and H about 30%. More correction means more squares, so the code gets denser and needs more size to scan reliably.</p><p>A logo in the middle works by deliberately covering part of the code and relying on that spare data. Use level H, keep the logo small, and test it. Campaign tags add to the problem in a quieter way: <code>?utm_source=press-kit&amp;utm_medium=qr&amp;utm_campaign=launch-2026</code> roughly doubles a short link, and a longer link makes a denser code. If the code has to be small, keep the link short.</p>

<h2>A QR code hides the link, so show it</h2>
<p>People cannot read a QR code. They have to trust it. Scammers know this: in 2022 the FBI warned that criminals were sticking their own codes over real ones on parking meters and posters to send people to fake payment pages. Attendees and journalists who have read those warnings hesitate before they scan.</p><p>That makes transparency part of the job. Print the short address next to the code (<em>yourbrand.com/press</em>), so people can see where it goes and type it if they would rather not scan. At events, check the printed codes on the day, in case someone has put a sticker over yours. A code that opens a page the reader expected builds a small amount of trust. A code that opens something else spends it.</p>

<h2>Counting scans without fooling yourself</h2>
<p>Campaign tags let you see visits from each printed item as their own line in Google Analytics or Plausible. That is useful: it tells you whether anyone used the code on the press kit, and whether the banner did better than the flyer.</p><p>Be careful what you call it in a report. Analytics counts visits that loaded the page, not scans, and not interest. One journalist can scan twice, and a camera preview can open the page without anyone reading it. Small numbers are normal for print. Report them as what they are, alongside the coverage and conversations that matter more. The guide on <a href="../how-to-measure-pr-results/index.html">how to measure PR results</a> covers the difference between outputs and outcomes.</p>

<h2>How PR teams use this</h2>
<ul><li><strong>Press kits:</strong> a code on the folder or the first page that opens the digital press room, with high-resolution photos and the latest release.</li><li><strong>Events and press conferences:</strong> a code on the backdrop, the media badge or the run-down that opens the release the moment it is published.</li><li><strong>Business cards:</strong> a code to your portfolio or contact page, which you can update when your title changes and the cards cannot.</li><li><strong>Product samples and launches:</strong> a code on the packaging sent to media that opens the fact sheet and the spokesperson contact.</li></ul>
