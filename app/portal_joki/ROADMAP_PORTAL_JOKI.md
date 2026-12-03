# Roadmap Penataan dan Pengembangan Portal Joki

**Dokumen acuan:** `ROADMAP_PORTAL_JOKI.md`\
**Proyek:** `/opt/web-admin`\
**Cakupan:** Backend, frontend, integrasi, keamanan, dan pengujian
Portal Joki\
**Prinsip utama:** Refactoring bertahap, backward compatibility, dan
tidak merusak fitur yang sudah berjalan.

------------------------------------------------------------------------

## 1. Tujuan

Roadmap ini menjadi acuan resmi penataan Portal Joki agar struktur
proyek lebih konsisten, modular, mudah dipelihara, dan siap dikembangkan
tanpa membangun ulang sistem.

Target utamanya:

1.  Mempertahankan backend, database, endpoint, routing, dan logika
    bisnis yang sudah berjalan.
2.  Menjadikan satu `Global Admin Layout` sebagai layout seluruh halaman
    Admin.
3.  Memisahkan CSS dan JavaScript global, reusable, dan khusus modul.
4.  Menstandarkan struktur template setiap modul.
5.  Memastikan Admin dan Joki menggunakan sumber data serta aturan
    bisnis yang konsisten.
6.  Memperkuat keamanan autentikasi, otorisasi, CSRF, session, dan akses
    data.
7.  Menyediakan proses pengujian dan rollback pada setiap tahap
    perubahan.

## 2. Prinsip yang Tidak Boleh Dilanggar

### 2.1 Backward compatibility

Selama refactoring, pertahankan hal-hal berikut kecuali ada persetujuan
perubahan tersendiri:

-   URL dan HTTP method endpoint.
-   Nama router dan mekanisme registrasinya.
-   Nama parameter request dan format response API.
-   Nama tabel, kolom, relasi, dan perilaku query database.
-   Aturan bisnis dan alur kerja yang sudah berjalan.
-   ID elemen HTML yang digunakan JavaScript.
-   Nama fungsi global, event, selector, dan kontrak AJAX yang masih
    digunakan.
-   Hak akses Admin dan Joki.
-   Format file, proses upload, serta lokasi penyimpanan yang sedang
    digunakan.

### 2.2 Perubahan kecil dan terukur

-   Kerjakan satu modul atau satu kelompok perubahan dalam satu waktu.
-   Jangan mengubah backend, database, dan frontend sekaligus dalam satu
    tahap.
-   Jangan menghapus file lama sebelum seluruh referensi dan
    dependensinya diperiksa.
-   Jangan mengubah nama file, fungsi, endpoint, atau elemen HTML hanya
    demi keseragaman.
-   Setiap perubahan harus dapat diuji dan dibatalkan secara terpisah.

### 2.3 Satu sumber kebenaran

-   Infrastruktur aplikasi tetap berada di `app/core/` dan
    `app/dependencies/`.
-   Logika bisnis berada di service.
-   Query database berada di repository.
-   Template hanya mengatur tampilan dan komposisi halaman.
-   JavaScript core hanya berisi fungsi lintas modul.
-   Komponen reusable tidak boleh menggandakan implementasi yang sudah
    tersedia.

------------------------------------------------------------------------

## 3. Arsitektur Target

Struktur berikut adalah target penataan. Ini bukan instruksi untuk
memindahkan semua file sekaligus. Struktur backend yang sudah berjalan
tetap dipertahankan.

``` text
/opt/web-admin/
├── app/
│   ├── main.py
│   ├── core/
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── auth.py
│   │   ├── middleware.py
│   │   ├── csrf.py
│   │   ├── routes.py
│   │   └── sidebar/
│   ├── dependencies/
│   │   └── auth.py
│   ├── utils/
│   └── portal_joki/
│       ├── admin/
│       │   ├── dashboard/
│       │   ├── master_joki/
│       │   ├── master_kloter/
│       │   ├── penugasan/
│       │   ├── catatan/
│       │   ├── calendar/
│       │   ├── holiday/
│       │   ├── review/
│       │   ├── rekap/
│       │   └── laporan/
│       ├── joki/
│       │   ├── auth.py
│       │   ├── dashboard.py
│       │   ├── penugasan/
│       │   └── profile.py
│       ├── services/
│       └── repositories/
│
├── templates/
│   ├── base.html
│   ├── partials/
│   │   ├── navbar.html
│   │   ├── footer.html
│   │   ├── sidebar/
│   │   └── components/
│   ├── portal_joki/
│   │   ├── admin/
│   │   │   ├── dashboard/
│   │   │   ├── master_joki/
│   │   │   ├── master_kloter/
│   │   │   ├── penugasan/
│   │   │   ├── catatan/
│   │   │   ├── calendar/
│   │   │   ├── holiday/
│   │   │   ├── review/
│   │   │   ├── rekap/
│   │   │   └── laporan/
│   │   └── joki/
│   │       ├── base.html
│   │       ├── dashboard.html
│   │       ├── penugasan/
│   │       └── profile.html
│   └── assets/
│       ├── css/
│       │   ├── core/
│       │   ├── components/
│       │   └── modules/
│       │       └── portal_joki/
│       ├── js/
│       │   ├── core/
│       │   ├── components/
│       │   └── modules/
│       │       └── portal_joki/
│       └── vendor/
└── ...
```

### Catatan arsitektur

-   `app/portal_joki/` tetap menjadi lokasi backend Portal Joki.
-   `app/core/` dan `app/dependencies/` merupakan infrastruktur bersama
    aplikasi utama.
-   `templates/base.html` menjadi Global Admin Layout setelah proses
    migrasi dan pengujian.
-   Halaman Joki tetap boleh menggunakan layout tersendiri karena
    kebutuhan navigasinya berbeda.
-   `templates/assets/` mengikuti konfigurasi static mount aplikasi.
    Jangan memindahkan aset sebelum URL static dan konfigurasi mount
    diverifikasi.
-   Nama folder pada target harus disesuaikan dengan file aktual. Jangan
    membuat duplikasi file hanya untuk memenuhi diagram.

------------------------------------------------------------------------

## 4. Peta Modul dan Tanggung Jawab

  -----------------------------------------------------------------------
  Modul                   Tanggung jawab          Hubungan utama
  ----------------------- ----------------------- -----------------------
  Dashboard               Ringkasan operasional   Penugasan, upload,
                          dan statistik           review, rekap

  Master Joki             Data dan status Joki    Penugasan, profil,
                                                  rekap

  Master Kloter           Pengelolaan kloter      Penugasan, kalender,
                                                  rekap

  Penugasan               Pembuatan dan           Joki, kloter, upload,
                          pengelolaan pekerjaan   review

  Catatan                 Catatan operasional     Admin dan aktivitas
                                                  operasional

  Kalender                Tampilan agenda dan     Penugasan, hari libur
                          jadwal                  

  Hari Libur              Data hari libur         Kalender dan
                                                  perencanaan

  Upload                  Penerimaan berkas hasil Penugasan dan review
                          kerja                   

  Review                  Pemeriksaan hasil dan   Upload, penugasan, Joki
                          permintaan revisi       

  Rekap                   Rekap hasil dan         Penugasan, review
                          aktivitas               

  Laporan                 Penyajian dan ekspor    Rekap dan data
                          laporan                 operasional
  -----------------------------------------------------------------------

Hubungan bisnis utama:

``` text
MASTER JOKI ───────┐
                   ├──> PENUGASAN ───> PORTAL JOKI
MASTER KLOTER ─────┘                      │
                                         ▼
                                       UPLOAD
                                         │
                                         ▼
                                       REVIEW
                                      /      \
                               DISETUJUI    REVISI
                                  │           │
                                  ▼           └──> Kembali ke Joki
                                REKAP
                                  │
                                  ▼
                                LAPORAN
                                  │
                                  ▼
                               DASHBOARD

KALENDER <── PENUGASAN + HARI LIBUR
CATATAN  <── Aktivitas operasional Admin
```

Diagram ini menggambarkan hubungan fungsional. Detail relasi dan status
tetap harus mengikuti implementasi serta schema database yang berlaku.

------------------------------------------------------------------------

## 5. Standar Backend

### 5.1 Pola tanggung jawab

``` text
HTTP Request
    |
    v
Router
    |
    v
Service
    |
    v
Repository
    |
    v
Database
```

-   **Router:** menerima request, validasi input HTTP, memanggil
    service, dan membentuk response.
-   **Service:** menjalankan aturan bisnis dan mengoordinasikan proses.
-   **Repository:** menjalankan query database.
-   **Dependency:** menyediakan autentikasi, otorisasi, dan konteks
    request.
-   **Core:** menyediakan infrastruktur bersama.

### 5.2 Aturan backend

-   Jangan menaruh query SQL baru di router jika pola repository sudah
    tersedia.
-   Jangan menggandakan aturan bisnis yang sama di Admin dan Joki.
-   Gunakan service bersama jika kedua sisi menjalankan proses bisnis
    yang sama.
-   Pertahankan dependency dan kontrak autentikasi yang sudah digunakan.
-   Hindari circular import.
-   Pastikan transaksi memiliki commit/rollback yang jelas.
-   Jangan mengubah schema database tanpa migration, backup, dan rencana
    rollback.
-   Jangan menghapus file legacy sebelum pencarian referensi import,
    template, dan pemanggilan runtime selesai.

### 5.3 Standar modul

Modul boleh memiliki file router/page/mutation/service terpisah sesuai
kompleksitas aktual. Tidak perlu memaksakan setiap modul mempunyai
susunan file identik jika tidak dibutuhkan.

------------------------------------------------------------------------

## 6. Standar Frontend

### 6.1 Layout

Target:

  ----------------------------------------------------------------------------
  Area                                Layout
  ----------------------------------- ----------------------------------------
  Seluruh halaman Admin, termasuk     `templates/base.html`
  Admin Portal Joki                   

  Portal pengguna Joki                `templates/portal_joki/joki/base.html`
  ----------------------------------------------------------------------------

Migrasi layout dilakukan bertahap. Layout lama tetap tersedia sampai
seluruh halaman yang menggunakannya sudah dipindahkan dan diuji.

### 6.2 Komponen global

Komponen yang layak distandarkan:

-   Navbar.
-   Sidebar Admin.
-   Sidebar Joki.
-   Footer.
-   Breadcrumb.
-   Alert/notifikasi.
-   Modal.
-   Tombol dan form.
-   Tabel dan pagination.
-   Loading state.
-   Empty state.
-   Konfirmasi tindakan.

Komponen hanya dijadikan global jika memang digunakan lintas modul dan
memiliki perilaku yang konsisten.

### 6.3 CSS

Pisahkan menjadi:

-   `core/`: reset, token tema, typography, layout global.
-   `components/`: style komponen reusable.
-   `modules/portal_joki/`: style khusus halaman atau modul.

Jangan memindahkan seluruh CSS inline sekaligus. Pindahkan per halaman
dan verifikasi tampilan sebelum melanjutkan.

### 6.4 JavaScript

Pisahkan menjadi:

-   `core/`: bootstrap aplikasi, sidebar, helper umum, CSRF helper.
-   `components/`: modal, notifikasi, tabel, konfirmasi.
-   `modules/portal_joki/`: fungsi khusus Dashboard, Penugasan, Catatan,
    dan modul lainnya.

Aturan penting:

-   Muat aset modul secara selektif.
-   Hindari menjalankan script modul pada halaman yang tidak memiliki
    elemennya.
-   Pertahankan ID HTML, selector, nama fungsi global, event, dan
    kontrak AJAX yang masih digunakan.
-   Gunakan namespace atau module scope untuk mencegah benturan nama.
-   Jangan menghapus fungsi lama sebelum seluruh pemanggilnya ditemukan
    dan dipindahkan.

------------------------------------------------------------------------

## 7. Roadmap Pelaksanaan

### Fase 0 --- Baseline, backup, dan inventarisasi

**Tujuan:** mempunyai titik pemulihan dan catatan perilaku aplikasi
sebelum perubahan.

Pekerjaan:

-   [ ] Backup `app/` dan `templates/`.
-   [ ] Backup database melalui prosedur PostgreSQL yang berlaku.
-   [ ] Catat versi kode/commit atau salinan baseline.
-   [ ] Inventarisasi seluruh URL Admin dan Joki.
-   [ ] Inventarisasi endpoint dan HTTP method.
-   [ ] Catat ID elemen HTML yang digunakan JavaScript.
-   [ ] Catat fungsi JavaScript global dan event penting.
-   [ ] Catat aset CSS/JS yang dimuat tiap halaman.
-   [ ] Catat fitur CRUD, upload, review, ekspor, filter, dan
    pagination.
-   [ ] Catat service, repository, dan tabel yang digunakan tiap modul.

**Kriteria selesai:**

-   Backup dapat dibaca dan diverifikasi.
-   Daftar halaman dan fitur utama tersedia.
-   Baseline error log dan status service tercatat.
-   Tidak ada perubahan fungsional pada aplikasi.

### Fase 1 --- Pengamanan fondasi aplikasi

**Tujuan:** mengurangi risiko keamanan sebelum refactoring UI.

Pekerjaan:

-   [ ] Pindahkan secret dari source code ke environment.
-   [ ] Rotasi kredensial yang pernah tersimpan di source code atau
    arsip.
-   [ ] Pastikan aplikasi gagal startup jika secret wajib tidak
    tersedia.
-   [ ] Aktifkan Secure Cookie pada deployment HTTPS.
-   [ ] Audit masa berlaku dan pencabutan session.
-   [ ] Audit CSRF untuk seluruh endpoint mutasi berbasis
    cookie/session.
-   [ ] Audit dependency autentikasi Admin dan Joki.
-   [ ] Audit ownership/IDOR pada detail, edit, hapus, download, dan
    upload pekerjaan.
-   [ ] Pastikan pesan error tidak membocorkan detail internal.
-   [ ] Audit validasi tipe, ukuran, nama, dan lokasi file upload.

**Kriteria selesai:**

-   Tidak ada secret produksi yang ditanam sebagai default source code.
-   Endpoint mutasi memiliki perlindungan CSRF yang sesuai.
-   Akses data Joki dibatasi pada data yang berhak diakses.
-   Perubahan keamanan telah diuji untuk Admin dan Joki.

### Fase 2 --- Infrastruktur static assets

**Tujuan:** memastikan lokasi dan URL aset konsisten sebelum memindahkan
file.

Pekerjaan:

-   [ ] Audit konfigurasi `StaticFiles` dan mount `/assets`.
-   [ ] Inventarisasi seluruh URL CSS, JS, gambar, dan vendor.
-   [ ] Identifikasi aset yang berada di luar direktori static mount.
-   [ ] Tentukan satu lokasi aset yang benar.
-   [ ] Perbaiki referensi yang 404 tanpa mengubah perilaku script.
-   [ ] Pastikan urutan pemuatan vendor dan core tetap benar.
-   [ ] Verifikasi cache dan versi aset bila mekanismenya digunakan.

**Kriteria selesai:**

-   Tidak ada aset wajib yang 404.
-   Semua halaman utama memuat CSS/JS yang dibutuhkan.
-   Tidak ada duplikasi vendor yang tidak disengaja.

### Fase 3 --- Global Admin Layout melalui pilot Dashboard

**Tujuan:** membangun standar layout tanpa memigrasikan semua halaman
sekaligus.

Pekerjaan:

-   [ ] Audit layout Admin utama dan layout Admin Portal Joki.
-   [ ] Tetapkan `templates/base.html` sebagai target Global Admin
    Layout.
-   [ ] Standarkan blok template: title, breadcrumb, content, CSS
    tambahan, JS tambahan.
-   [ ] Standarkan navbar dan footer.
-   [ ] Integrasikan sidebar melalui mekanisme menu/permission yang
    sudah ada.
-   [ ] Migrasikan Dashboard Portal Joki sebagai halaman pilot.
-   [ ] Pertahankan URL, data context, ID elemen, dan fungsi Dashboard.
-   [ ] Uji tampilan desktop dan mobile.
-   [ ] Uji sidebar aktif, navbar, notifikasi, card, tabel, kalender,
    dan modal.

**Kriteria selesai:**

-   Dashboard menggunakan Global Admin Layout.
-   Seluruh fitur Dashboard tetap berjalan.
-   Tidak ada error template, static asset, atau JavaScript.
-   Layout lama masih tersedia sebagai fallback sampai migrasi
    berikutnya selesai.

### Fase 4 --- Standarisasi komponen reusable

**Tujuan:** mengurangi duplikasi UI dengan risiko perubahan yang
terkendali.

Pekerjaan:

-   [ ] Inventarisasi komponen yang benar-benar dipakai lintas modul.
-   [ ] Standarkan alert/notifikasi.
-   [ ] Standarkan modal.
-   [ ] Standarkan form dan validasi tampilan.
-   [ ] Standarkan tabel, filter, dan pagination.
-   [ ] Standarkan loading dan empty state.
-   [ ] Migrasikan satu komponen pada satu waktu.
-   [ ] Verifikasi semua pemanggil komponen lama sebelum penghapusan.

**Kriteria selesai:**

-   Komponen reusable memiliki kontrak yang terdokumentasi.
-   Modul lama tidak kehilangan perilaku.
-   Tidak ada duplikasi komponen baru yang tidak diperlukan.

### Fase 5 --- Modularisasi CSS dan JavaScript

**Tujuan:** memisahkan aset global dan aset modul.

Pekerjaan:

-   [ ] Pindahkan CSS global yang sudah terverifikasi ke `css/core/`.
-   [ ] Pindahkan CSS komponen ke `css/components/`.
-   [ ] Pindahkan CSS khusus modul ke `css/modules/portal_joki/`.
-   [ ] Pindahkan JavaScript global ke `js/core/`.
-   [ ] Pindahkan helper UI reusable ke `js/components/`.
-   [ ] Pindahkan JavaScript halaman ke `js/modules/portal_joki/`.
-   [ ] Muat aset modul secara selektif melalui block template.
-   [ ] Pertahankan selector, ID, event, fungsi, dan kontrak AJAX.
-   [ ] Hilangkan inline code hanya setelah penggantinya lulus
    pengujian.

**Kriteria selesai:**

-   Aset tiap halaman terpetakan.
-   Tidak ada error JavaScript.
-   Fungsi lama tetap berjalan.
-   Aset modul tidak dimuat secara tidak perlu di halaman lain.

### Fase 6 --- Migrasi halaman Admin per modul

**Tujuan:** menerapkan layout dan komponen standar ke semua halaman
Admin.

Urutan yang disarankan:

1.  [ ] Dashboard.
2.  [ ] Master Joki.
3.  [ ] Master Kloter.
4.  [ ] Penugasan.
5.  [ ] Catatan.
6.  [ ] Kalender.
7.  [ ] Hari Libur.
8.  [ ] Review.
9.  [ ] Rekap.
10. [ ] Laporan.

Untuk setiap modul:

-   [ ] Audit template dan aset yang sedang digunakan.
-   [ ] Catat fitur yang sudah ada.
-   [ ] Migrasikan layout.
-   [ ] Migrasikan komponen yang relevan.
-   [ ] Pindahkan CSS/JS secara bertahap.
-   [ ] Pertahankan kontrak backend.
-   [ ] Uji seluruh fitur.
-   [ ] Catat hasil pengujian sebelum lanjut.

**Kriteria selesai per modul:**

-   Halaman dapat dibuka.
-   Fitur lama tetap tersedia.
-   CRUD dan operasi terkait berfungsi.
-   Filter, pencarian, pagination, dan AJAX berfungsi.
-   Tidak ada error browser atau server yang baru.
-   Hak akses sesuai peran.

### Fase 7 --- Penataan Portal Joki (pengguna)

**Tujuan:** menyelaraskan frontend pengguna tanpa memaksakan layout
Admin.

Pekerjaan:

-   [ ] Pertahankan layout Joki tersendiri.
-   [ ] Samakan token warna, typography, spacing, dan komponen dasar
    dengan standar visual global jika sesuai.
-   [ ] Modularisasi dashboard Joki.
-   [ ] Modularisasi daftar dan detail penugasan.
-   [ ] Modularisasi upload.
-   [ ] Modularisasi profil.
-   [ ] Uji responsivitas dan alur pengguna.

**Kriteria selesai:**

-   Layout Joki tetap sesuai kebutuhan pengguna.
-   Alur login, melihat tugas, upload, revisi, dan profil tetap
    berjalan.
-   Tidak ada kebocoran akses antar akun Joki.

### Fase 8 --- Integrasi, regresi, dan pembersihan

**Tujuan:** memastikan seluruh modul bekerja sebagai satu sistem.

Pekerjaan:

-   [ ] Uji alur Master Joki → Penugasan → Joki → Upload → Review →
    Rekap → Laporan.
-   [ ] Uji hubungan Penugasan dengan Kalender dan Hari Libur.
-   [ ] Uji Catatan dan Dashboard.
-   [ ] Uji seluruh endpoint utama.
-   [ ] Uji hak akses Admin dan Joki.
-   [ ] Uji transaksi dan rollback pada operasi multi-tabel.
-   [ ] Audit log error setelah deployment.
-   [ ] Cari template, CSS, JS, dan Python file yang tidak lagi
    direferensikan.
-   [ ] Hapus file lama hanya setelah bukti tidak ada dependensi.
-   [ ] Perbarui dokumentasi struktur proyek.

**Kriteria selesai:**

-   Seluruh alur bisnis utama lulus pengujian.
-   Tidak ada regresi yang diketahui.
-   File legacy yang dihapus telah diverifikasi tidak digunakan.
-   Dokumentasi sesuai struktur aktual.

------------------------------------------------------------------------

## 8. Checklist Pengujian Wajib per Modul

Gunakan checklist ini sebelum menyatakan satu modul selesai.

### Tampilan dan aset

-   [ ] Halaman dapat dibuka.
-   [ ] Layout global tampil benar.
-   [ ] Sidebar dan menu aktif benar.
-   [ ] Navbar dan footer tampil benar.
-   [ ] CSS tidak 404.
-   [ ] JavaScript tidak 404.
-   [ ] Tidak ada error di browser console.
-   [ ] Responsif pada ukuran layar yang relevan.

### Fitur

-   [ ] Tambah data.
-   [ ] Detail data.
-   [ ] Edit data.
-   [ ] Hapus data.
-   [ ] Pencarian.
-   [ ] Filter.
-   [ ] Pagination.
-   [ ] Modal.
-   [ ] Notifikasi.
-   [ ] Loading dan empty state.
-   [ ] Export/download jika tersedia.
-   [ ] Upload jika tersedia.

### Integrasi dan keamanan

-   [ ] Endpoint lama tetap sama.
-   [ ] Request dan response tetap kompatibel.
-   [ ] Data tersimpan dengan benar.
-   [ ] Transaksi gagal melakukan rollback dengan benar.
-   [ ] Admin hanya dapat mengakses fungsi yang diizinkan.
-   [ ] Joki hanya dapat mengakses data miliknya.
-   [ ] CSRF divalidasi pada operasi yang relevan.
-   [ ] File upload tidak dapat diakses tanpa otorisasi jika bersifat
    privat.

------------------------------------------------------------------------

## 9. Strategi Backup, Deployment, dan Rollback

Sebelum setiap fase:

1.  Buat backup kode.
2.  Catat commit atau versi baseline.
3.  Backup database jika perubahan menyentuh data atau schema.
4.  Catat service dan konfigurasi deployment.
5.  Simpan daftar file yang diubah.

Sebelum deployment:

-   Jalankan pemeriksaan sintaks Python.
-   Jalankan pemeriksaan import dan registrasi router.
-   Jalankan tes yang tersedia.
-   Periksa template yang berubah.
-   Periksa URL static.
-   Pastikan konfigurasi environment tersedia.

Sesudah deployment:

-   Periksa status service.
-   Periksa log startup.
-   Buka halaman yang berubah.
-   Uji satu alur utama per modul.
-   Periksa error 404/500 dan JavaScript console.

Jika terjadi regresi:

-   Hentikan migrasi berikutnya.
-   Kembalikan file dari baseline atau rollback commit.
-   Pulihkan database hanya jika memang ada perubahan data/schema yang
    memerlukannya.
-   Jangan menutupi error dengan mengubah banyak komponen sekaligus.

**Catatan:** backup kode saja tidak cukup untuk rollback perubahan
schema atau data database.

------------------------------------------------------------------------

## 10. Aturan Review Perubahan

Setiap pekerjaan refactoring harus menyertakan catatan:

``` text
Nama modul:
Tujuan perubahan:
File yang diubah:
File baru:
File yang dihapus:
Endpoint yang terdampak:
ID/selector JavaScript yang terdampak:
Service/repository yang terdampak:
Perubahan database:
Fitur yang diuji:
Hasil pengujian:
Risiko:
Cara rollback:
```

Perubahan tidak boleh dianggap selesai hanya karena halaman berhasil
dibuka. Semua fungsi yang sebelumnya tersedia harus diuji.

------------------------------------------------------------------------

## 11. Hal yang Tidak Boleh Dilakukan

-   Jangan membangun ulang Portal Joki dari nol.
-   Jangan memindahkan seluruh backend sekaligus.
-   Jangan mengganti nama endpoint tanpa kebutuhan dan persetujuan.
-   Jangan mengubah schema database hanya untuk menyesuaikan struktur
    folder.
-   Jangan menghapus file lama berdasarkan nama atau dugaan.
-   Jangan mengganti ID elemen HTML yang dipakai JavaScript.
-   Jangan mengganti format response API tanpa migrasi yang
    direncanakan.
-   Jangan memuat seluruh JavaScript modul di setiap halaman.
-   Jangan membuat service atau repository duplikat untuk proses bisnis
    yang sama.
-   Jangan mengubah tampilan dengan mengorbankan fitur yang sudah ada.
-   Jangan melakukan beberapa fase besar sekaligus tanpa pengujian.

------------------------------------------------------------------------

## 12. Definisi Selesai Proyek

Penataan Portal Joki dapat dinyatakan selesai jika:

-   [ ] Backend tetap modular dan stabil.
-   [ ] Router dan endpoint lama tetap kompatibel.
-   [ ] Admin menggunakan satu Global Admin Layout.
-   [ ] Joki tetap memiliki layout yang sesuai kebutuhan pengguna.
-   [ ] Komponen UI reusable digunakan secara konsisten.
-   [ ] CSS dan JavaScript terpisah antara core, components, dan
    modules.
-   [ ] Aset dimuat secara selektif.
-   [ ] Service dan repository menjadi sumber logika bisnis serta query
    bersama.
-   [ ] Autentikasi, otorisasi, CSRF, dan ownership telah diuji.
-   [ ] Seluruh alur operasional utama lulus uji regresi.
-   [ ] Tidak ada error baru yang belum ditangani.
-   [ ] Dokumentasi struktur dan prosedur pengembangan diperbarui.

------------------------------------------------------------------------

## 13. Keputusan Arsitektur Final

Keputusan yang menjadi pegangan selama pengembangan:

1.  **Backend dipertahankan:** struktur `app/portal_joki/admin`,
    `app/portal_joki/joki`, `services`, dan `repositories` tidak
    dirombak tanpa alasan teknis yang jelas.
2.  **Satu Global Admin Layout:** seluruh halaman Admin, termasuk Portal
    Joki, diarahkan menggunakan `templates/base.html` setelah migrasi
    dan pengujian.
3.  **Layout Joki terpisah:** halaman pengguna Joki tetap boleh
    menggunakan layout khusus.
4.  **Frontend modular:** CSS dan JavaScript dibagi menjadi core,
    components, dan modules.
5.  **Satu sumber logika bisnis:** Admin dan Joki menggunakan
    service/repository bersama untuk proses bisnis yang sama.
6.  **Backward compatibility:** endpoint, database, ID HTML, kontrak
    JavaScript, dan fitur yang sudah berjalan dipertahankan.
7.  **Migrasi bertahap:** Dashboard menjadi pilot, kemudian modul lain
    dimigrasikan satu per satu.
8.  **Pengujian wajib:** tidak ada modul yang dinyatakan selesai sebelum
    fitur dan integrasinya diuji.

**Acuan utama:** stabilitas sistem lebih penting daripada kecepatan
merapikan struktur. Setiap refactoring harus memberikan peningkatan yang
terukur tanpa menghilangkan kemampuan aplikasi yang sudah berjalan.
