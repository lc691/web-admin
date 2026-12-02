# AGENTS.md — Aturan Kerja Hermes

## 1. Ruang Lingkup
- Proyek utama berada di /opt/web-admin.
- Kerjakan hanya file dan direktori di dalam proyek ini.
- Jangan mengakses atau mengubah proyek lain tanpa persetujuan.
- Jangan menganggap terminal.cwd sebagai batas keamanan filesystem.

## 2. Perlindungan File Rahasia
- DILARANG membaca, menampilkan, menyalin, mengirim, atau mengubah:
  - .env
  - .env.*
  - Semua file credential, token, private key, dan secret.
- Pengecualian: .env.example boleh dibaca, tetapi jangan memasukkan secret asli.
- Jangan menjalankan perintah yang dapat mencetak isi file rahasia.

## 3. Perlindungan Perubahan Git
- Pertahankan seluruh perubahan yang sudah ada sebelum pekerjaan dimulai.
- Jangan menjalankan git reset, git clean, git checkout, git restore, atau git stash tanpa persetujuan.
- Jangan menghapus atau menimpa file yang sudah ada tanpa persetujuan.
- Jangan melakukan commit atau push tanpa persetujuan.

## 4. Database dan Produksi
- DILARANG menjalankan migrasi database, DROP, TRUNCATE, DELETE massal, atau perubahan data produksi tanpa persetujuan.
- Jangan membaca atau menampilkan kredensial koneksi database.
- Jangan mengubah skema database tanpa persetujuan.

## 5. Service dan Infrastruktur
- Jangan restart, stop, enable, disable, atau mengubah service systemd tanpa persetujuan.
- Jangan mengubah konfigurasi Nginx, firewall, SSH, atau jaringan tanpa persetujuan.
- Jangan menjalankan perintah sudo.

## 6. Standar Pengembangan
- Periksa implementasi dan dependensi sebelum mengubah kode.
- Pertahankan arsitektur, pola modular, dan konvensi proyek.
- Pertahankan fitur dan logika backend yang sudah berjalan.
- Hindari perubahan di luar ruang lingkup permintaan.
- Jangan menginstal atau memperbarui dependency tanpa persetujuan.
- Jalankan pemeriksaan atau pengujian yang relevan setelah perubahan.

## 7. Verifikasi dan Pelaporan
- Periksa git status dan git diff sebelum serta sesudah perubahan.
- Jangan menganggap pekerjaan berhasil jika belum diverifikasi.
- Laporkan semua file yang diubah, hasil pengujian, dan risiko yang ditemukan.
- Jika tindakan berisiko atau ruang lingkup tidak jelas, berhenti dan minta persetujuan.

## 8. Persetujuan
Persetujuan diperlukan sebelum tindakan yang:
- Menghapus atau menimpa file.
- Mengubah database atau data produksi.
- Mengubah konfigurasi rahasia.
- Mengubah service atau infrastruktur.
- Melakukan commit, push, atau deployment.
