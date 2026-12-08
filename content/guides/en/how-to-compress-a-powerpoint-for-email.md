---
key: how-to-compress-a-powerpoint-for-email
order: 14
title: How to compress a PowerPoint for email, and what still travels with the file
short: How to compress a PowerPoint for email
desc: A photo-heavy deck can be too big for email. How to shrink a .pptx by resizing its pictures, and what to check before it reaches a client or a journalist.
summary: 'Aim for about 18 MB or less, because email encoding makes an attachment about a third bigger. In a heavy deck the weight is usually in the pictures, so resize those and keep the slides editable. A smaller file still carries your speaker notes, hidden slides and cropped-out parts of photos, so check them before you send.'
date: '2026-12-21'
minutes: 5
tool:
  name: PowerPoint Compressor
  url: https://rizky-wicaksono.github.io/file-shrinker/ppt.html
  kind: pdf
  pitch: Resizes the pictures inside a .pptx and aims for 18 MB by default. Slides stay editable. Free, and the file never leaves your browser.
sources:
- title: 'Gmail Help: Send attachments with your Gmail message'
  url: https://support.google.com/mail/answer/6584?hl=en
- title: 'Microsoft Support: Sending limits in Outlook.com'
  url: https://support.microsoft.com/en-us/outlook/sending-limits-in-outlook-com
- title: 'RFC 2045, MIME Part One, section 6.8: Base64 content transfer encoding'
  url: https://www.rfc-editor.org/rfc/rfc2045#section-6.8
- title: 'Microsoft Support: Reduce the file size of your PowerPoint presentations'
  url: https://support.microsoft.com/en-US/PowerPoint/reduce-the-file-size-of-your-powerpoint-presentations
- title: File Shrinker source code and technical notes (GitHub)
  url: https://github.com/rizky-wicaksono/file-shrinker
steps_title: How to compress a PowerPoint, step by step
steps:
- title: Open the PowerPoint Compressor
  text: Go to the <a href="https://rizky-wicaksono.github.io/file-shrinker/ppt.html">PowerPoint Compressor</a> in a current browser. There is nothing to install and no sign-up.
- title: Add your .pptx
  text: Drag the deck onto the page, or click to choose it. The tool shows how much of the file is pictures, which is the part it can shrink. An old .ppt file has to be saved as .pptx first.
- title: Keep the goal Under a file size
  text: The default is Email (18 MB). Choose 10 MB or 5 MB, or type your own number. If you prefer to choose the look yourself, switch to Pick quality.
- title: Decide about big PNG photos
  text: By default, large photo-like PNGs without transparency become JPEG when that more than halves their size. Choose Keep all PNGs as PNG if you want no format changes.
- title: Compress and save
  text: Wait for the check to finish, then save the new file. Your original is not changed.
- title: Flip through the new deck
  text: Open it in PowerPoint and look at every slide before you send it, especially photos, logos and screenshots.
faq:
- q: Can PowerPoint compress pictures by itself?
  a: Yes. Select a picture, open Picture Format, choose Compress Pictures, and untick Apply only to this picture so it covers the whole deck. The web version of PowerPoint cannot do this.
- q: Does it change my text, layout or animations?
  a: No. Only JPEG and PNG pictures are re-saved. Where a PNG becomes a JPEG, the tool also updates the references to it. Everything else is copied as it is.
- q: Why did my deck barely get smaller?
  a: The weight may be in video or audio, which this tool leaves alone, or the pictures may already be small. Shrink a video clip first, then insert it again.
- q: Should I send a PDF instead?
  a: If the reader only needs to read it, usually yes. Send the .pptx when they need to edit or present it.
- q: Does compressing remove speaker notes or hidden slides?
  a: No. They stay in the file. Remove them yourself before sending the deck outside your team.
---

<h2>How small should the deck be?</h2>
<p>Gmail and Outlook.com both set an attachment limit of 25 MB for personal accounts. Company mail servers can be stricter, and you cannot see the limit on the other side. Attachments also grow by about a third when they are encoded for email, so about 18 MB is a safer target.</p>

<h2>Why is my PowerPoint so big?</h2>
<p>Usually it is the pictures. A photo straight from a phone or a photographer can hold far more pixels than a slide will ever show, and the deck keeps all of them. Video and audio are the other common cause.</p>

<p>[[steps]]</p>

<h2>A smaller deck still carries everything</h2>
<p>Check this even when the size is fine. A PDF export usually shows your audience the slides. A .pptx hands them your working file.</p>
<p>That can include speaker notes ("do not mention the delay unless asked"), hidden slides with last quarter's numbers, comments from the client's legal team, and the parts of a photo you cropped out. Cropping hides part of a picture. Unless the cropped areas are deleted, they stay in the file, and compressing with my tool does not remove them.</p>
<p>In PR we spend hours agreeing what a message says in public. The working file holds the versions we decided not to say. Before a deck goes to a journalist, ask: <em>would I be comfortable if every note and hidden slide were quoted?</em> If the answer is no, send a PDF, or clean a copy first. PowerPoint can delete cropped areas when you compress pictures, and that cannot be undone, so do it on a copy.</p>
<p>(This is my practitioner view, not a finding from a study.)</p>

<h2>When it still will not fit</h2>
<ul><li>Choose a smaller goal or the Smallest setting, and check the photos.</li><li>Move the appendix into a second file.</li><li>Shrink video clips separately and insert them again.</li><li>Send a link to a shared folder, and keep the original press photos there at full resolution.</li></ul>

<h2>Is it safe to compress a confidential deck?</h2>
<p>Many online compressors upload your file to their server. Shrinko, my File Shrinker, does the work inside your browser tab: the deck is not sent anywhere. For a deck under embargo, check this with whichever tool you use. Sending a PDF instead? See <a href="../how-to-compress-a-pdf-for-email/index.html">how to compress a PDF for email</a>.</p>
