---
key: how-to-remove-hidden-metadata-before-sending-a-press-release
order: 12
title: How to remove hidden metadata before you send a press release, and what your files say about you
short: How to remove hidden metadata from a press release
desc: A press release file can carry the agency's name, the client's comments and the sentence legal deleted. What Word and PDF files keep, two cases where it leaked, and how to send a clean copy.
summary: 'Word and PDF files keep information you cannot see on the page: the author and company, who saved it last, editing time, comments, tracked changes, template paths and, in PDFs, earlier saved versions. Before a press release, press kit or draft goes to a journalist or a client, open it in a metadata cleaner, check what it found, remove it, and read the cleaned copy before you send it. Accept or reject every tracked change yourself first, and remember that a black box drawn over text in a PDF does not delete the text underneath.'
date: '2026-12-14'
minutes: 7
tool:
  name: Metadata Cleaner
  url: https://rizky-wicaksono.github.io/metadata-cleaner/
  kind: pdf
  pitch: See the names, comments, tracked changes and earlier versions hidden in a PDF or Word file, remove them, and check the cleaned copy. Free, and your files never leave your browser.
sources:
- title: 'Microsoft Support: Remove hidden data and personal information by inspecting documents, presentations, or workbooks'
  url: https://support.microsoft.com/en-us/office/remove-hidden-data-and-personal-information-by-inspecting-documents-presentations-or-workbooks-356b7b5d-77af-44fe-a07f-9aa4d085966f
- title: 'Richard M. Smith on the names found in the UK government Iraq dossier Word file (Politech, June 2003)'
  url: https://seclists.org/politech/2003/Jun/105
- title: 'The Motley Fool: SCO aimed at Bank of America (March 2004)'
  url: https://www.fool.com/investing/general/2004/03/08/sco-aimed-at-bank-of-america.aspx
- title: 'ABA Journal: Hidden agendas (metadata in legal documents)'
  url: https://abajournal.com/magazine/article/hidden_agendas
- title: Metadata Cleaner source code (GitHub)
  url: https://github.com/rizky-wicaksono/rizky-wicaksono.github.io/tree/main/metadata-cleaner
steps_title: How to clean a press release file before you send it
steps:
- title: Finish the review first
  text: In Word, go through every tracked change and accept or reject it yourself, and resolve or delete the comments. A cleaner can accept changes for you, but only you know whether the deleted sentence should stay deleted.
- title: Open the Metadata Cleaner
  text: Go to the <a href="https://rizky-wicaksono.github.io/metadata-cleaner/">Metadata Cleaner</a> and drop the PDF or Word file in. You can add a whole press kit at once. Nothing is uploaded.
- title: Read what it found
  text: Look at the “In your file” column. Names you did not expect, a client in the custom properties, a template path with someone's user name, or a PDF with earlier saved versions are the things to take seriously.
- title: Download the cleaned copy
  text: The “Cleaned copy” column is read back from the new file, so it shows what is really left. Download it. The file name stays the same, so rename it if the name itself says “draft”, “v7” or the client's internal code.
- title: Open it and read it once more
  text: Open the cleaned file, check that the text, layout and photos are right, and send that file, not the one in your downloads folder from last week.
faq:
- q: What is metadata in a Word or PDF file?
  a: It is information about the document that is stored in the file but not shown on the page. Word keeps the author, the person who saved it last, the company, dates, total editing time and the template, plus comments and tracked changes. PDFs keep a title, author, the app that made them, dates, an XMP metadata block, annotations and sometimes earlier saved versions.
- q: Does saving as PDF remove metadata?
  a: Not all of it. Word copies the title, author and other properties into the PDF, and a PDF exported with markup shown will show the comments and tracked changes on the page. Check the PDF itself before you send it.
- q: Does the Metadata Cleaner upload my files?
  a: No. The files are read and cleaned inside your browser tab, and the page is set up so it cannot send data anywhere. Nothing is saved after you close it.
- q: Will removing metadata change how my document looks?
  a: No. Properties, comments and history are removed, but the text, layout and pictures stay the same. If you let the tool accept tracked changes, the document shows the accepted version, so read it before you send it.
- q: Can it remove a client name that is written on the page?
  a: No. It removes hidden information, not words you can see. A client name in a header, a footer or the file name stays. Hidden white text and black boxes drawn over text in a PDF also stay, so use proper redaction for those.
- q: Is it dishonest to remove metadata from a press release?
  a: Removing your colleagues' names and comments from a file is ordinary care, like not forwarding an internal email thread. It becomes a problem only if you use it to hide who is really speaking when that matters to the reader, for example an opinion piece written by an agency under a client's name without the client owning every word.
---

<h2>The file talks even when the page does not</h2>
<p>A press release is carefully written. Every word on the page has been approved, sometimes by four people. Then it is sent as an attachment, and the attachment carries a second document that nobody approved: the file's own record of who made it, when, with what, and what they said to each other along the way.</p><p>Most of the time nobody looks. But journalists are trained to be curious, and finding the author of a Word file takes two clicks in <em>File &gt; Properties</em>. Once it is out, it is out. You cannot recall an attachment from a newsroom inbox.</p>

<h2>What a typical press release file carries</h2>
<p>Run a few real press releases through a metadata cleaner and the same things come up again and again:</p><ul><li><strong>Author and “last saved by”.</strong> Often the agency account executive, not the spokesperson quoted in the release. Sometimes a person who left the agency years ago, because the file started as last year's template.</li><li><strong>Company and template.</strong> The agency's name, or another client's, because someone reused a document. The template path can include a user name, as in <code>C:\Users\budi.santoso\Templates\</code>.</li><li><strong>Dates and editing time.</strong> A “breaking” announcement created three months ago, with 300 minutes of editing, tells its own story.</li><li><strong>Comments.</strong> “Client wants to soften the recall part.” “Legal says we cannot say first.” These are the notes that should never leave the building.</li><li><strong>Tracked changes.</strong> The deleted sentence is still in the file. Anyone who switches Word to show markup can read what the client first wanted to say, and what they decided not to.</li><li><strong>In PDFs, earlier versions.</strong> Some apps save a PDF by adding changes to the end of the file. The earlier version, with its old title or old numbers, can still be pulled out.</li></ul>

<h2>Two cases worth knowing</h2>
<p>In 2003 the UK government put a dossier on Iraq on the Downing Street website as a Word file, for the press to use. A researcher looked at the revision history inside it and found the names of four people who had worked on it, which led to questions about who had really written it and where parts of it came from. The story about the file became part of the story about the dossier.</p><p>In March 2004 the software company SCO filed a lawsuit against DaimlerChrysler. Reporters who opened the Word version of the complaint found tracked changes showing that an earlier draft had named Bank of America as the defendant. A routine filing became a story about a lawsuit that was never filed.</p><p>Neither was a PR team's mistake, but both are the kind of thing that happens to PR teams. The common thread is not carelessness with words. It is forgetting that the file is a document too.</p>

<p>[[steps]]</p>

<h2>Who wrote this? The ghostwriting question</h2>
<p>Much of PR is writing in someone else's voice. The CEO's quote, the op-ed under the founder's name, the minister's speech. That is normal and widely understood, and most readers do not mind who typed it as long as the person named stands behind every word.</p><p>Metadata makes that arrangement visible in a clumsy way. A journalist who sees an agency name in an op-ed's properties may wonder whether the byline is real. So here is a question worth sitting with (practitioner view, not a rule): <strong>if a reader found the metadata, would it embarrass you, or just reveal ordinary teamwork?</strong> If it is ordinary teamwork, cleaning the file is simple hygiene, like not forwarding the internal email thread. If it would embarrass you, the problem is not the metadata. Fix the arrangement, and make sure the person named has read and owned the piece.</p>

<h2>A PDF is not a locked box</h2>
<p>Many teams send PDFs because they feel final. They are better than Word files, but not by as much as people think.</p><ul><li><strong>Exporting to PDF copies properties across.</strong> The Word title (often the template's title, or “Draft v3”) and author usually end up in the PDF.</li><li><strong>Comments can travel.</strong> If Word was showing markup when you exported, the comments and deletions are printed into the PDF for everyone to see.</li><li><strong>A black box is not redaction.</strong> Drawing a black rectangle over a number in a PDF hides it on screen, but the text is still underneath and can be copied out. A metadata cleaner does not fix this. Use a real redaction tool, or remove the text from the source file and export again.</li></ul>

<h2>A send-ready habit for agencies</h2>
<p>The fix is not a tool. It is a moment in the process. My practitioner advice: add one line to the final approval checklist, <em>“file cleaned and re-read.”</em> It takes a minute, it is the same minute every time, and it protects the client from a story about the file instead of the news.</p><ul><li>Keep one clean master template, with no names, no company and no old comments in its properties.</li><li>Finish review in Word, then clean, then export or attach. In that order.</li><li>Name files for the reader: <em>Brand X - Press release - 1 Dec 2026.pdf</em>, not <em>PR_draft_v7_FINAL_client-edit.docx</em>.</li><li>Clean the whole press kit, including fact sheets and photo captions, not just the release.</li></ul>
