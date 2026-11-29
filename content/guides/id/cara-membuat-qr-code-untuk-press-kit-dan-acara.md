---
key: how-to-make-a-qr-code-for-press-kits-and-events
order: 11
title: Cara membuat QR code untuk press kit atau acara, dan kenapa itu janji yang Anda cetak
short: Cara membuat QR code untuk press kit atau acara
desc: QR code yang dicetak hidup lebih lama dari kampanyenya. Cara membuat QR code yang terbaca, ke mana mengarahkannya, seberapa besar mencetaknya, dan kenapa tautan di baliknya lebih penting dari polanya.
summary: 'Arahkan QR code ke halaman di domain yang Anda kendalikan, bukan ke tautan “QR dinamis” versi uji coba atau file yang bisa dipindahkan orang. Pakai kode gelap di atas latar terang, sisakan zona kosong selebar empat modul di sekelilingnya, dan cetak minimal 2 cm untuk dipindai dari dekat, atau sekitar sepersepuluh jarak pindai untuk spanduk. Pakai koreksi kesalahan H kalau menambahkan logo. Cetak alamat web pendek di bawah kode supaya orang tahu ke mana kode itu mengarah, dan pindai file finalnya dengan dua ponsel sebelum dikirim ke percetakan.'
date: '2026-12-06'
minutes: 7
tool:
  name: Pembuat QR Code
  url: https://rizky-wicaksono.github.io/qr-code-generator/?lang=id
  kind: qr
  pitch: Buat QR code untuk tautan atau teks, dengan warna, koreksi kesalahan, dan logo pilihan Anda, lalu unduh PNG atau SVG untuk dicetak. Gratis, tanpa watermark, tidak kedaluwarsa, dan tidak ada yang diunggah.
sources:
- title: 'DENSO WAVE (penemu QR code): Error correction feature'
  url: https://www.qrcode.com/en/about/error_correction.html
- title: 'DENSO WAVE: Point for determining the code area (zona kosong)'
  url: https://www.qrcode.com/en/howto/code.html
- title: 'FBI Internet Crime Complaint Center: Cybercriminals tampering with QR codes to steal victim funds (2022)'
  url: https://www.ic3.gov/PSA/2022/PSA220118
- title: 'Google Analytics Help: URL builders, collect campaign data with custom URLs'
  url: https://support.google.com/analytics/answer/10917952
- title: Pustaka QR Code generator dari Project Nayuki (dipakai alat ini, lisensi MIT)
  url: https://www.nayuki.io/page/qr-code-generator-library
- title: Kode sumber Pembuat QR Code (GitHub)
  url: https://github.com/rizky-wicaksono/rizky-wicaksono.github.io/tree/main/qr-code-generator
steps_title: Cara membuat QR code untuk dicetak, langkah demi langkah
steps:
- title: Tentukan ke mana kode mengarah
  text: Pilih halaman yang Anda kendalikan, misalnya <code>merekanda.com/press</code>, bukan file di drive bersama atau tautan dari layanan QR versi uji coba. Kalau halamannya belum ada, buat dulu.
- title: Buka Pembuat QR Code
  text: Buka <a href="https://rizky-wicaksono.github.io/qr-code-generator/?lang=id">Pembuat QR Code</a> dan tempel tautannya. Kalau Anda tidak menulis <code>https://</code>, alat ini menambahkannya dan menunjukkan tautan akhirnya.
- title: Tambahkan tag kampanye kalau ingin menghitung kunjungan
  text: Buka “Lacak pindaian dengan tag kampanye” dan isi source seperti <code>press-kit</code> atau <code>spanduk-hall-3</code>. Pakai source berbeda untuk tiap barang cetak, supaya nanti bisa dibedakan.
- title: Pilih warna dan koreksi kesalahan
  text: Tetap pakai kode gelap di atas latar terang dan perhatikan angka kontras di bawah pilihan warna. M cocok untuk kebanyakan cetakan. Pilih H untuk spanduk di luar ruangan; alat ini otomatis pindah ke H kalau Anda menambahkan logo.
- title: Unduh SVG untuk cetak, PNG untuk layar
  text: Kirim SVG ke desainer atau percetakan, karena tetap tajam di ukuran berapa pun. Pakai PNG 1024 atau 2048 px untuk slide, email, dan media sosial.
- title: Pindai di ukuran akhirnya
  text: Cetak contoh di ukuran sebenarnya, atau tampilkan di layar dengan ukuran itu, lalu pindai dengan dua ponsel berbeda, satu iPhone dan satu Android kalau bisa. Pastikan yang terbuka adalah halaman yang benar, bukan sekadar halaman apa saja.
faq:
- q: Apakah QR code bisa kedaluwarsa?
  a: QR code statis tidak. Tautannya tertulis langsung di pola kode, jadi kode itu berfungsi selama halaman tujuannya masih ada. Kode yang “kedaluwarsa” biasanya kode dinamis dari layanan berbayar, yang mengarah ke tautan pengalih milik layanan itu dan berhenti bekerja saat langganan atau masa uji cobanya habis.
- q: Apa beda QR code statis dan dinamis?
  a: Kode statis menyimpan tautan Anda langsung. Kode dinamis menyimpan tautan pendek di server pihak lain, yang lalu meneruskan orang ke halaman Anda. Kode dinamis memungkinkan tujuan diubah dan pindaian dihitung, tapi materi cetak Anda jadi bergantung pada perusahaan itu. Manfaat yang hampir sama bisa didapat dengan mengarahkan kode statis ke halaman di domain sendiri dan mengatur pengalihannya sendiri.
- q: Seberapa besar QR code harus dicetak?
  a: Untuk dipindai dari dekat, seperti kartu nama atau press kit, minimal sekitar 2 cm. Untuk jarak lebih jauh, patokan umum adalah lebar sepersepuluh jarak pindai, jadi spanduk yang dipindai dari 3 meter butuh kode selebar sekitar 30 cm. Tautan yang lebih panjang membuat kode lebih rapat, dan butuh ukuran lebih besar.
- q: Bisakah menaruh logo di tengah QR code?
  a: Bisa, kalau logonya kecil dan koreksi kesalahannya tinggi. Level H membuat kode tetap terbaca walau sekitar 30% bagiannya rusak atau tertutup. Alat ini pindah ke H saat Anda menambahkan logo dan menjaga logo di bawah seperempat lebar kode. Tetap selalu uji dulu.
- q: Sebaiknya unduh PNG atau SVG?
  a: SVG untuk apa pun yang dicetak, karena file vektor tetap tajam di ukuran berapa pun. PNG untuk layar, slide, dan pesan.
- q: Apakah Pembuat QR Code gratis dan menambahkan watermark?
  a: Gratis, tanpa watermark, tanpa daftar, dan tidak kedaluwarsa. Alat ini berjalan di browser Anda, jadi tautan dan logo Anda tidak diunggah ke mana pun.
---

<h2>QR code adalah janji yang Anda cetak</h2>
<p>Sebagian besar materi PR hidup sebentar di internet dan lama di atas kertas. Press kit tersimpan di laci wartawan selama setahun. Standing banner dipakai lagi di acara tahun depan. Kartu nama ditemukan di dompet dua pekerjaan kemudian. Setiap QR code yang dicetak di sana membuat janji yang sama: pindai saya, dan Anda akan sampai di tempat yang berguna.</p><p>Janji itu lebih bergantung pada tautan di baliknya daripada pada kotak-kotak hitam putihnya. Polanya permanen begitu dicetak. Tujuannya tidak.</p>

<h2>Siapa pemilik tautannya, dia pemilik materi cetak Anda</h2>
<p>Cari “QR code generator” dan banyak hasil teratas membuat kode “dinamis”. Kode di cetakan Anda tidak berisi tautan Anda, tapi tautan pendek milik perusahaan itu, yang lalu meneruskan orang ke halaman Anda. Begitulah mereka bisa menawarkan hitungan pindaian dan perubahan tujuan. Itu juga sebabnya, saat masa uji coba habis atau langganan berhenti, kode di dua ribu brosur yang sudah dicetak bisa membuka halaman pendaftaran, bukan siaran pers Anda.</p><p>Beberapa pertanyaan yang layak diajukan sebelum apa pun dikirim ke percetakan (saran praktisi, bukan aturan):</p><ul><li><strong>Domain siapa yang ada di tautan?</strong> Kalau bukan milik Anda atau klien, orang lain yang menentukan apakah kode itu terus berfungsi.</li><li><strong>Apakah halaman ini masih ada tahun depan?</strong> Microsite kampanye sering diturunkan. Halaman tetap seperti <code>/press</code> atau <code>/newsroom</code> yang terus Anda perbarui lebih aman daripada halaman khusus satu peluncuran.</li><li><strong>Bisakah orang memindahkan filenya?</strong> Tautan ke PDF di drive bersama putus begitu ada yang merapikan folder atau mengubah siapa yang boleh membukanya.</li></ul><p>Solusinya sederhana: kode statis yang mengarah ke halaman di domain yang Anda kendalikan. Kalau tujuannya harus berubah, ubah lewat pengalihan (redirect) di situs sendiri. Anda tetap luwes seperti kode dinamis, tanpa menyewanya.</p>

<p>[[steps]]</p>

<h2>Ukuran, kontras, dan zona kosong</h2>
<p>Kamera ponsel cukup pemaaf, cetakan tidak. Kebanyakan QR code yang gagal disebabkan salah satu dari tiga hal.</p><ul><li><strong>Kontras terlalu rendah.</strong> Kode abu-abu muda, atau biru merek di atas biru tua merek, bisa terlihat baik di monitor tapi gagal di kertas doff di bawah lampu acara. Tetap pakai kode gelap di atas latar terang. Alat ini menampilkan rasio kontras dan memberi peringatan di bawah 4,5:1.</li><li><strong>Tidak ada zona kosong.</strong> Standar QR code meminta margin kosong selebar empat modul di setiap sisi (satu modul adalah satu kotak kecil). Desainer sering memotongnya supaya muat di tata letak, atau menaruh kode di atas foto. Biarkan marginnya.</li><li><strong>Terlalu kecil untuk jaraknya.</strong> Sekitar 2 cm cukup untuk benda yang dipegang. Untuk jarak lebih jauh, patokan umumnya lebar sepersepuluh jarak pindai. Kode di backdrop yang dipindai dari 3 meter butuh sekitar 30 cm.</li></ul><p>Kode terang di atas latar gelap adalah kasus khusus. Kamera iPhone dan Android terbaru biasanya bisa membacanya, tapi banyak aplikasi pemindai lama tidak. Kalau latar gelap memang bagian dari desain, taruh kodenya di dalam kotak terang.</p>

<h2>Koreksi kesalahan, logo, dan kenapa makin rapat makin buruk</h2>
<p>Setiap QR code membawa data cadangan supaya tetap terbaca saat sebagian kotor, sobek, atau tertutup. Ada empat level: L memulihkan sekitar 7%, M sekitar 15%, Q sekitar 25%, dan H sekitar 30%. Makin tinggi koreksinya, makin banyak kotaknya, jadi kode makin rapat dan butuh ukuran lebih besar supaya andal dipindai.</p><p>Logo di tengah bekerja dengan sengaja menutup sebagian kode dan mengandalkan data cadangan itu. Pakai level H, buat logonya kecil, dan uji. Tag kampanye menambah masalah dengan cara yang lebih halus: <code>?utm_source=press-kit&amp;utm_medium=qr&amp;utm_campaign=peluncuran-2026</code> kira-kira menggandakan panjang tautan pendek, dan tautan yang lebih panjang membuat kode lebih rapat. Kalau kodenya harus kecil, buat tautannya pendek.</p>

<h2>QR code menyembunyikan tautan, jadi tunjukkan</h2>
<p>Orang tidak bisa membaca QR code. Mereka harus memercayainya. Penipu tahu itu: pada 2022 FBI memperingatkan bahwa pelaku menempel kode mereka sendiri di atas kode asli di meteran parkir dan poster untuk mengarahkan orang ke halaman pembayaran palsu. Peserta acara dan wartawan yang pernah membaca peringatan seperti itu ragu sebelum memindai.</p><p>Karena itu, keterbukaan jadi bagian dari pekerjaan. Cetak alamat pendek di samping kode (<em>merekanda.com/press</em>), supaya orang tahu ke mana kode itu mengarah dan bisa mengetiknya kalau tidak mau memindai. Di acara, cek kode yang dicetak pada hari itu, siapa tahu ada yang menempelkan stiker di atasnya. Kode yang membuka halaman yang diharapkan pembaca membangun sedikit kepercayaan. Kode yang membuka hal lain menghabiskannya.</p>

<h2>Menghitung pindaian tanpa menipu diri sendiri</h2>
<p>Tag kampanye membuat kunjungan dari tiap barang cetak muncul sebagai baris tersendiri di Google Analytics atau Plausible. Itu berguna: Anda jadi tahu apakah ada yang memakai kode di press kit, dan apakah spanduk lebih efektif dari flyer.</p><p>Hati-hati menyebutnya di laporan. Analytics menghitung kunjungan yang memuat halaman, bukan pindaian, apalagi minat. Satu wartawan bisa memindai dua kali, dan pratinjau kamera bisa membuka halaman tanpa ada yang membacanya. Angka kecil itu wajar untuk materi cetak. Laporkan apa adanya, berdampingan dengan liputan dan percakapan yang lebih penting. Panduan <a href="../cara-mengukur-hasil-pr/index.html">cara mengukur hasil PR</a> membahas beda output dan outcome.</p>

<h2>Cara tim PR memakainya</h2>
<ul><li><strong>Press kit:</strong> kode di map atau halaman pertama yang membuka ruang pers digital, berisi foto resolusi tinggi dan siaran pers terbaru.</li><li><strong>Acara dan konferensi pers:</strong> kode di backdrop, kartu identitas media, atau rundown yang membuka siaran pers begitu dipublikasikan.</li><li><strong>Kartu nama:</strong> kode ke halaman portofolio atau kontak, yang bisa Anda perbarui saat jabatan berubah, sementara kartunya tidak bisa.</li><li><strong>Sampel produk dan peluncuran:</strong> kode di kemasan yang dikirim ke media, membuka lembar fakta dan kontak juru bicara.</li></ul>
