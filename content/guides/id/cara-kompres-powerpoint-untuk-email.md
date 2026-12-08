---
key: how-to-compress-a-powerpoint-for-email
order: 14
title: Cara kompres PowerPoint untuk email, dan apa saja yang ikut terkirim
short: Cara kompres PowerPoint untuk email
desc: Deck penuh foto bisa terlalu besar untuk email. Cara mengecilkan .pptx lewat gambarnya, dan apa yang perlu dicek sebelum sampai ke klien atau wartawan.
summary: 'Targetkan sekitar 18 MB atau kurang, karena encoding email membuat lampiran sekitar sepertiga lebih besar. Pada deck yang berat, bobotnya biasanya ada di gambar, jadi kecilkan gambarnya dan slide tetap bisa diedit. File yang lebih kecil tetap membawa catatan pembicara, slide tersembunyi, dan bagian foto yang sudah di-crop, jadi cek dulu sebelum dikirim.'
date: '2026-12-21'
minutes: 5
tool:
  name: PowerPoint Compressor
  url: https://rizky-wicaksono.github.io/file-shrinker/ppt.html
  kind: pdf
  pitch: Mengecilkan gambar di dalam .pptx, dengan target bawaan 18 MB. Slide tetap bisa diedit. Gratis, dan file tidak pernah keluar dari browser Anda.
sources:
- title: 'Gmail Help: Send attachments with your Gmail message'
  url: https://support.google.com/mail/answer/6584?hl=en
- title: 'Microsoft Support: Sending limits in Outlook.com'
  url: https://support.microsoft.com/en-us/outlook/sending-limits-in-outlook-com
- title: 'RFC 2045, MIME Part One, section 6.8: Base64 content transfer encoding'
  url: https://www.rfc-editor.org/rfc/rfc2045#section-6.8
- title: 'Microsoft Support: Reduce the file size of your PowerPoint presentations'
  url: https://support.microsoft.com/en-US/PowerPoint/reduce-the-file-size-of-your-powerpoint-presentations
- title: Kode sumber dan catatan teknis File Shrinker (GitHub)
  url: https://github.com/rizky-wicaksono/file-shrinker
steps_title: Cara kompres PowerPoint, langkah demi langkah
steps:
- title: Buka PowerPoint Compressor
  text: Buka <a href="https://rizky-wicaksono.github.io/file-shrinker/ppt.html">PowerPoint Compressor</a> di browser versi terbaru. Tidak perlu memasang apa pun dan tidak perlu mendaftar.
- title: Masukkan file .pptx
  text: Seret deck ke halaman, atau klik untuk memilihnya. Alat ini menunjukkan berapa bagian file yang berupa gambar, yaitu bagian yang bisa dikecilkan. File .ppt lama harus disimpan dulu sebagai .pptx.
- title: Biarkan tujuan di Under a file size
  text: Bawaannya Email (18 MB). Pilih 10 MB atau 5 MB, atau ketik angka sendiri. Kalau ingin menentukan sendiri tampilannya, pindah ke Pick quality.
- title: Tentukan soal foto PNG yang besar
  text: Secara bawaan, PNG besar yang mirip foto dan tidak transparan diubah menjadi JPEG kalau ukurannya jadi kurang dari separuh. Pilih Keep all PNGs as PNG kalau tidak ingin format berubah.
- title: Kompres dan simpan
  text: Tunggu pemeriksaan selesai, lalu simpan file barunya. File asli tidak berubah.
- title: Lihat ulang semua slide
  text: Buka di PowerPoint dan periksa setiap slide sebelum dikirim, terutama foto, logo, dan tangkapan layar.
faq:
- q: Apakah PowerPoint bisa mengompres gambar sendiri?
  a: Bisa. Pilih sebuah gambar, buka Picture Format, pilih Compress Pictures, lalu hapus centang Apply only to this picture supaya berlaku untuk seluruh deck. PowerPoint versi web tidak bisa melakukan ini.
- q: Apakah teks, tata letak, atau animasi berubah?
  a: Tidak. Hanya gambar JPEG dan PNG yang disimpan ulang. Kalau PNG diubah menjadi JPEG, rujukan ke gambar itu ikut diperbarui. Bagian lain disalin apa adanya.
- q: Kenapa deck saya hampir tidak mengecil?
  a: Mungkin bobotnya ada di video atau audio, yang tidak disentuh alat ini, atau gambarnya sudah kecil. Kecilkan dulu klip videonya, lalu masukkan lagi.
- q: Lebih baik kirim PDF saja?
  a: Kalau penerima hanya perlu membaca, biasanya iya. Kirim .pptx kalau mereka perlu mengedit atau mempresentasikannya.
- q: Apakah kompres menghapus catatan pembicara atau slide tersembunyi?
  a: Tidak. Keduanya tetap ada di file. Hapus sendiri sebelum deck dikirim ke luar tim.
---

<h2>Seberapa kecil deck-nya harus dibuat?</h2>
<p>Gmail dan Outlook.com sama-sama membatasi lampiran 25 MB untuk akun pribadi. Server email kantor bisa lebih ketat, dan Anda tidak bisa melihat batas di sisi penerima. Lampiran juga membesar sekitar sepertiga saat di-encode untuk email, jadi sekitar 18 MB adalah target yang lebih aman.</p>

<h2>Kenapa file PowerPoint saya besar sekali?</h2>
<p>Biasanya karena gambar. Foto langsung dari ponsel atau fotografer bisa berisi jauh lebih banyak piksel daripada yang akan tampil di slide, dan deck menyimpan semuanya. Penyebab umum lainnya adalah video dan audio.</p>

<p>[[steps]]</p>

<h2>Deck yang lebih kecil tetap membawa semuanya</h2>
<p>Bagian ini tetap saya cek walaupun ukurannya sudah aman. Ekspor PDF biasanya hanya memperlihatkan slide kepada pembaca. File .pptx menyerahkan file kerja Anda.</p>
<p>Isinya bisa mencakup catatan pembicara ("jangan bahas keterlambatan kecuali ditanya"), slide tersembunyi berisi angka kuartal lalu, komentar dari tim legal klien, dan bagian foto yang sudah Anda crop. Crop hanya menyembunyikan sebagian gambar. Selama area yang dipotong tidak dihapus, ia tetap ada di file, dan kompres dengan alat saya tidak menghapusnya.</p>
<p>Di PR, kita menghabiskan berjam-jam menyepakati apa yang disampaikan ke publik. File kerja menyimpan versi yang kita putuskan untuk tidak sampaikan. Sebelum deck dikirim ke wartawan, tanyakan: <em>apakah saya nyaman kalau semua catatan dan slide tersembunyi dikutip?</em> Kalau tidak, kirim PDF, atau bersihkan dulu salinannya. PowerPoint bisa menghapus area crop saat mengompres gambar, dan itu tidak bisa dibatalkan, jadi lakukan pada salinan.</p>
<p>(Ini pandangan saya sebagai praktisi, bukan temuan dari sebuah studi.)</p>

<h2>Kalau masih belum muat</h2>
<ul><li>Pilih target yang lebih kecil atau tingkat Smallest, lalu cek fotonya.</li><li>Pindahkan lampiran deck ke file kedua.</li><li>Kecilkan klip video secara terpisah lalu masukkan lagi.</li><li>Kirim tautan ke folder bersama, dan simpan foto pers asli di sana dalam resolusi penuh.</li></ul>

<h2>Amankah mengompres deck rahasia?</h2>
<p>Banyak kompresor online mengunggah file Anda ke server mereka. Shrinko, File Shrinker buatan saya, bekerja di dalam tab browser Anda: deck tidak dikirim ke mana pun. Untuk deck yang masih embargo, cek hal ini pada alat apa pun yang Anda pakai. Mau kirim PDF saja? Lihat <a href="../cara-kompres-pdf-untuk-email/index.html">cara kompres PDF untuk email</a>.</p>
