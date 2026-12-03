# Roadmap Pengembangan Portal Joki

**Dokumen perencanaan lanjutan**
**Status:** Disepakati sebagai daftar kandidat pengembangan
**Tanggal:** 2 Desember 2026

---

## 1. Tujuan Pengembangan

Mengembangkan Portal Joki menjadi sistem manajemen pekerjaan yang lengkap, bukan sekadar halaman untuk melihat penugasan dan mengunggah hasil.

Sistem diharapkan membantu Joki:

- Memahami prioritas dan tenggat pekerjaan.
- Mengelola proses pengerjaan dan revisi.
- Mengunggah serta menelusuri hasil pekerjaan.
- Menerima informasi penting tepat waktu.
- Memantau produktivitas dan riwayat aktivitas.

Sistem juga diharapkan membantu Admin:

- Memantau pekerjaan dan beban kerja setiap Joki.
- Memberikan instruksi dan revisi secara terstruktur.
- Menelusuri riwayat pekerjaan.
- Memantau performa dan pembayaran jika modul keuangan digunakan.

## 2. Prinsip Implementasi

1. **Pertahankan fitur yang sudah berjalan.** Jangan menghapus atau mengubah perilaku backend yang ada tanpa alasan dan persetujuan.
2. **Audit sebelum mengembangkan.** Periksa route, service, repository, model, skema database, template, JavaScript, dan CSS yang sudah tersedia.
3. **Modular dan konsisten.** Ikuti arsitektur modular proyek dan standar visual Catatan Harian: modern, elegan, bersih, konsisten, serta responsif.
4. **Keamanan sejak awal.** Pertahankan CSRF, pemeriksaan autentikasi, otorisasi kepemilikan data (IDOR), validasi input, dan pembatasan akses file.
5. **Tidak membuat asumsi skema.** Cocokkan query dengan skema database aktual sebelum menulis migrasi atau kode.
6. **Riwayat harus dapat ditelusuri.** Perubahan status, upload, revisi, persetujuan, dan aktivitas penting perlu memiliki jejak audit.
7. **Implementasi bertahap.** Setiap tahap harus dapat diperiksa dan diuji sebelum berlanjut.
8. **Jangan mengubah produksi tanpa persetujuan eksplisit.** Tidak menjalankan migrasi, mengubah data, konfigurasi, dependensi, restart service, commit, push, atau deploy tanpa izin.

## 3. Peta Modul dan Fitur

### A. Manajemen Pekerjaan

| Fitur                       | Deskripsi                                              | Prioritas |
| --------------------------- | ------------------------------------------------------ | --------- |
| Daftar pekerjaan prioritas  | Mengurutkan pekerjaan berdasarkan deadline dan urgensi | Tinggi    |
| Deadline countdown          | Menampilkan sisa waktu menuju tenggat                  | Tinggi    |
| Kanban pekerjaan            | Tampilan kolom Pending, Dikerjakan, Revisi, Selesai    | Tinggi    |
| Filter pekerjaan            | Filter tanggal, status, kloter, dan kriteria relevan   | Tinggi    |
| Pencarian cepat             | Pencarian berdasarkan judul atau nomor pekerjaan       | Sedang    |
| Kalender deadline           | Kalender pekerjaan berdasarkan tanggal tenggat         | Tinggi    |
| Penanda pekerjaan terlambat | Menandai pekerjaan yang melewati deadline              | Tinggi    |
| Estimasi beban kerja        | Menampilkan jumlah pekerjaan aktif per Joki            | Sedang    |

**Catatan aturan bisnis:** Definisi status dan transisi status harus mengikuti alur backend yang berlaku. Jangan mengasumsikan bahwa perubahan tampilan Kanban boleh mengubah status secara langsung.

### B. Upload dan Pengelolaan Hasil

| Fitur                  | Deskripsi                                                                |
| ---------------------- | ------------------------------------------------------------------------ |
| Multi upload           | Mengunggah beberapa file dalam satu proses                               |
| Drag & drop            | Memasukkan file melalui area unggah                                      |
| Preview sebelum upload | Memeriksa file sebelum dikirim                                           |
| Kompresi otomatis      | Mengurangi ukuran gambar dengan tetap menjaga keterbacaan                |
| Riwayat upload         | Menampilkan semua versi/file yang pernah diunggah                        |
| Hapus upload           | Menghapus file dengan otorisasi dan aturan yang jelas                    |
| Ganti file             | Mengunggah pengganti dengan tetap menjaga riwayat                        |
| Progress upload        | Menampilkan progres unggah                                               |
| Upload per nomor       | Mengelompokkan file berdasarkan nomor pekerjaan                          |
| Download semua         | Mengunduh kumpulan hasil dalam ZIP                                       |
| Tandai hasil utama     | Menandai file yang menjadi hasil utama                                   |
| Catatan per file       | Menambahkan keterangan untuk setiap file                                 |
| Status pemeriksaan     | Menampilkan apakah file belum diperiksa, diterima, atau perlu diperbaiki |

**Catatan keamanan dan integritas:**

- Validasi ukuran, ekstensi, MIME, dan signature/isi file.
- Gunakan nama file acak/UUID; jangan mempercayai nama file dari pengguna.
- Pastikan file hanya dapat diakses oleh pihak yang berwenang.
- Bersihkan file fisik jika penyimpanan metadata gagal.
- Tangani file yatim dan kegagalan proses secara aman.
- Pastikan operasi upload bersamaan tidak menghasilkan nomor yang duplikat.
- Jangan mengekspos direktori penyimpanan privat melalui static URL.

### C. Notifikasi dan Pengingat

| Fitur               | Deskripsi                                 | Prioritas |
| ------------------- | ----------------------------------------- | --------- |
| Penugasan baru      | Pemberitahuan ketika tugas baru diberikan | Tinggi    |
| Pengingat deadline  | Pengingat sebelum tenggat                 | Tinggi    |
| Notifikasi revisi   | Pemberitahuan saat Admin meminta revisi   | Tinggi    |
| Persetujuan hasil   | Pemberitahuan ketika pekerjaan disetujui  | Tinggi    |
| Pekerjaan terlambat | Pemberitahuan ketika melewati tenggat     | Tinggi    |
| Pusat notifikasi    | Riwayat notifikasi dalam satu halaman     | Tinggi    |
| Notifikasi Telegram | Mengirim notifikasi melalui bot Telegram  | Tinggi    |

Notifikasi harus memiliki status sudah/belum dibaca, waktu kejadian, tautan ke konteks penugasan, dan pencegahan notifikasi ganda. Jadwal pengingat harus mengikuti deadline dan zona waktu operasional yang disepakati.

### D. Komunikasi Joki dan Admin

| Fitur                      | Deskripsi                                                                 |
| -------------------------- | ------------------------------------------------------------------------- |
| Diskusi penugasan          | Ruang diskusi khusus per penugasan                                        |
| Catatan revisi terstruktur | Bagian yang salah, nomor terkait, instruksi, lampiran, dan tenggat revisi |
| Riwayat komunikasi         | Menyimpan percakapan dan catatan berdasarkan penugasan                    |
| Lampiran diskusi           | Mengirim gambar/dokumen pendukung dengan validasi akses                   |
| Penanda pesan baru         | Menunjukkan pesan yang belum dibaca                                       |

Komunikasi harus terikat pada penugasan tertentu agar konteks tidak tercampur dengan pekerjaan lain.

### E. Produktivitas dan Performa

| Fitur                      | Deskripsi                                    |
| -------------------------- | -------------------------------------------- |
| Statistik produktivitas    | Jumlah pekerjaan selesai                     |
| Grafik performa            | Tren penyelesaian harian/mingguan/bulanan    |
| Rata-rata waktu pengerjaan | Mengukur durasi dari mulai hingga selesai    |
| Tingkat revisi             | Persentase pekerjaan yang membutuhkan revisi |
| Ketepatan waktu            | Persentase pekerjaan selesai sesuai tenggat  |
| Riwayat aktivitas          | Mencatat aktivitas penting                   |
| Target harian              | Target pekerjaan per hari                    |
| Pencapaian/badge           | Apresiasi atas pencapaian tertentu           |

Contoh badge: 10, 50, atau 100 pekerjaan selesai; konsistensi penyelesaian; dan tingkat ketepatan waktu. Indikator harus transparan dan tidak menjadi satu-satunya dasar penilaian Joki.

### F. Keuangan dan Penghasilan

Fitur ini dikembangkan jika model tarif dan transaksi memang digunakan dalam operasional.

| Fitur                      | Deskripsi                     |
| -------------------------- | ----------------------------- |
| Total penghasilan          | Ringkasan pendapatan Joki     |
| Penghasilan harian/bulanan | Rekap menurut periode         |
| Riwayat pembayaran         | Daftar transaksi pembayaran   |
| Status pembayaran          | Pending, diproses, dibayar    |
| Detail tarif               | Tarif menurut jenis pekerjaan |
| Rekap penghasilan          | Ekspor laporan PDF/Excel      |

Sebelum implementasi, tetapkan sumber data transaksi, aturan tarif, perhitungan revisi/pembatalan, periode, dan otorisasi akses ke data keuangan.

### G. Keamanan dan Kontrol Akun

| Fitur                  | Deskripsi                                    |
| ---------------------- | -------------------------------------------- |
| Riwayat login          | Waktu dan hasil login                        |
| Informasi perangkat    | Informasi perangkat/sesi secara proporsional |
| Logout semua perangkat | Mengakhiri seluruh sesi aktif                |
| Ganti password         | Pengelolaan kredensial                       |
| Notifikasi login baru  | Pemberitahuan aktivitas login baru           |
| Batas percobaan login  | Perlindungan brute-force                     |
| Audit aktivitas        | Jejak perubahan data penting                 |

Hindari menyimpan informasi perangkat atau alamat IP lebih banyak dari yang diperlukan. Terapkan kebijakan retensi dan akses terhadap log.

## 4. Rancangan Dashboard Joki

Susunan dashboard yang diusulkan:

1. **Ringkasan statistik:** Total Penugasan, Pending, Dikerjakan, Revisi, dan Selesai.
2. **Pekerjaan prioritas:** Urutkan berdasarkan deadline terdekat, pekerjaan revisi, dan pekerjaan terlambat.
3. **Kalender pekerjaan:** Tampilkan jadwal dan deadline.
4. **Grafik produktivitas:** Tren penyelesaian 7 atau 30 hari.
5. **Aktivitas terbaru:** Penugasan baru, upload, revisi, dan persetujuan.
6. **Notifikasi:** Ringkasan informasi yang belum dibaca.

Dashboard harus tetap ringan, responsif, dan tidak menampilkan data milik Joki lain.

## 5. Tahapan Implementasi yang Diusulkan

### Tahap 0 — Audit dan pemetaan

- Inventarisasi seluruh route, service, repository, model, template, dan aset.
- Cocokkan kode dengan skema database aktual.
- Petakan alur status penugasan.
- Periksa autentikasi, CSRF, IDOR, dan akses file.
- Tandai fitur yang sudah tersedia, parsial, bermasalah, atau belum ada.

**Hasil:** Peta kondisi aktual dan daftar pekerjaan teknis.

### Tahap 1 — Fondasi operasional

- Stabilkan autentikasi dan session.
- Pastikan isolasi data per Joki.
- Finalisasi upload, preview, riwayat, dan validasi file.
- Pastikan transisi status penugasan konsisten.
- Tambahkan penanda deadline dan pekerjaan terlambat.

**Hasil:** Alur inti pekerjaan aman dan stabil.

### Tahap 2 — Manajemen pekerjaan

- Daftar prioritas.
- Countdown deadline.
- Kanban.
- Filter dan pencarian.
- Kalender deadline.
- Ringkasan beban kerja.

**Hasil:** Joki dapat mengelola pekerjaan secara terstruktur.

### Tahap 3 — Notifikasi dan komunikasi

- Pusat notifikasi.
- Pengingat deadline.
- Notifikasi tugas, revisi, dan persetujuan.
- Integrasi Telegram.
- Diskusi dan catatan revisi.

**Hasil:** Komunikasi terpusat dan keterlambatan dapat dikurangi.

### Tahap 4 — Produktivitas dan audit

- Statistik performa.
- Grafik produktivitas.
- Riwayat aktivitas.
- Target dan pencapaian.

**Hasil:** Joki dan Admin dapat memantau produktivitas berdasarkan data.

### Tahap 5 — Keuangan

- Model tarif.
- Rekap penghasilan.
- Riwayat dan status pembayaran.
- Ekspor laporan.

**Hasil:** Transparansi perhitungan penghasilan, jika dibutuhkan oleh operasional.

### Tahap 6 — Penyempurnaan UI/UX

- Konsistensi visual seluruh modul.
- Responsivitas desktop dan mobile.
- Optimasi tabel, modal, notifikasi, dan navigasi.
- Aksesibilitas dan performa.

Penyelarasan UI dapat dilakukan bertahap pada setiap modul, bukan harus menunggu tahap terakhir.

## 6. Kriteria Selesai Setiap Fitur

Sebuah fitur dinyatakan selesai setelah:

- Route dan dependency berjalan sesuai otorisasi.
- Validasi input dan aturan bisnis diterapkan di backend.
- Query sesuai dengan skema database.
- Tidak membuka akses data lintas Joki.
- CSRF dan keamanan file diterapkan jika relevan.
- Tampilan responsif dan konsisten.
- Kondisi sukses, gagal, kosong, dan loading ditangani.
- Pengujian fungsi utama dan kasus batas dilakukan.
- Fitur lama tetap berjalan.
- Perubahan database dan konfigurasi terdokumentasi.

## 7. Keputusan yang Perlu Ditetapkan Saat Mulai

Sebelum implementasi fitur yang bergantung pada aturan bisnis, konfirmasikan:

1. **Deadline:** Apakah semua penugasan wajib memiliki deadline? Bagaimana perlakuan jika deadline diubah Admin?
2. **Status:** Siapa yang berhak mengubah status dan transisi mana yang diperbolehkan?
3. **Upload:** Apakah file lama boleh dihapus, atau harus disimpan sebagai riwayat permanen?
4. **Revisi:** Apakah revisi memiliki deadline tersendiri dan batas jumlah revisi?
5. **Notifikasi:** Kanal utama notifikasi: dalam aplikasi, Telegram, atau keduanya?
6. **Diskusi:** Apakah Joki dan Admin boleh saling mengirim pesan bebas, atau hanya catatan terkait pekerjaan?
7. **Keuangan:** Apakah tarif dihitung per tugas, per hasil, per nomor, atau berdasarkan aturan lain?

## 8. Catatan untuk Sesi Berikutnya

Mulai dari **Tahap 0 — Audit dan pemetaan**, menggunakan ZIP/source Portal Joki terbaru sebagai acuan.

Urutan kerja:

1. Periksa struktur proyek dan seluruh modul Joki.
2. Cocokkan route dengan service dan repository.
3. Cocokkan query dengan skema database.
4. Tandai fitur yang sudah ada agar tidak dibuat ulang.
5. Identifikasi bug dan celah integrasi.
6. Susun implementasi modular per fitur.
7. Buat perubahan dan paket final setelah kode diperiksa.

**Batasan:** Jangan menghapus fitur lama, mengganti aturan bisnis tanpa persetujuan, atau mengubah produksi tanpa izin eksplisit.

---

## Ringkasan Arah

Target akhirnya adalah Portal Joki yang memiliki:

- Manajemen pekerjaan dan deadline.
- Upload hasil yang aman dan memiliki riwayat.
- Notifikasi dan pengingat otomatis.
- Komunikasi terpusat dengan Admin.
- Statistik produktivitas.
- Riwayat aktivitas dan audit.
- Pengelolaan penghasilan WAJIB.
- Keamanan akun dan data.
- UI modern, elegan, bersih, dan responsif.

Dokumen ini menjadi **roadmap pengembangan Portal Joki** untuk sesi pengerjaan berikutnya.
