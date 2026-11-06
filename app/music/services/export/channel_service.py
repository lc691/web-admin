"""
Channel Excel Export Service
============================
Menyediakan fungsi export lagu ke workbook Excel, baik per channel
maupun seluruh channel.
"""

# ==========================================================
# [locked] IMPORT DEPENDENSI
# ==========================================================
# Keterangan fungsi:
# Mengimpor modul standar (defaultdict, BytesIO) dan library
# openpyxl (Workbook, Font, PatternFill, get_column_letter)
# yang dibutuhkan untuk membangun file Excel.
# ==========================================================

from __future__ import annotations

from collections import defaultdict
from io import BytesIO

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter


# ==========================================================
# [locked] KONSTANTA EXPORT
# ==========================================================
# Keterangan fungsi:
# Menyimpan daftar header kolom (Judul lebih dulu, lalu Artis),
# style header (font & fill), batas lebar kolom, dan nama
# channel default.
# ==========================================================

EXPORT_HEADERS = [
    "Song ID",
    "Artist ID",
    "Channel ID",
    "Channel",
    "Judul",
    "Artis",
    "Nama Artis Asli",
    "Target Artist ID",
    "Tanggal Rilis",
    "Status Rilis",
    "YouTube URL",
]

HEADER_FONT = Font(
    bold=True,
    color="FFFFFF",
)

HEADER_FILL = PatternFill(
    fill_type="solid",
    fgColor="245A81",
)

MAX_COLUMN_WIDTH = 55
DEFAULT_CHANNEL_NAME = "Tanpa Channel"


# ==========================================================
# [locked] HELPER: _append_song_rows(ws, songs)
# ==========================================================
# Keterangan fungsi:
# Menambahkan baris header lalu seluruh baris data lagu ke
# worksheet (urutan: Judul dulu, lalu Artis), kemudian
# memanggil _format_sheet(ws).
# ==========================================================

def _append_song_rows(ws, songs) -> None:
    """Menambahkan header dan data lagu ke worksheet."""

    # [locked] Step 1: tulis baris header ke worksheet.
    ws.append(EXPORT_HEADERS)

    # [locked] Step 2: iterasi setiap lagu dan tulis baris datanya.
    # Urutan data mengikuti header: Judul dulu, lalu Artis.
    for song in songs:
        artist_name = song.get("artist")

        ws.append(
            [
                song.get("song_id"),
                song.get("artist_id"),
                song.get("channel_id"),
                song.get("channel_name"),
                song.get("title"),
                artist_name,
                artist_name,
                None,
                song.get("release_date"),
                song.get("status"),
                song.get("youtube_url"),
            ]
        )

    # [locked] Step 3: format tampilan worksheet.
    _format_sheet(ws)


# ==========================================================
# [locked] HELPER: _format_sheet(ws)
# ==========================================================
# Keterangan fungsi:
# Mengatur tampilan worksheet: freeze pane, auto filter,
# menyembunyikan kolom "Nama Artis Asli", mewarnai header,
# dan menyesuaikan lebar kolom.
# ==========================================================

def _format_sheet(ws) -> None:
    """Mengatur tampilan worksheet Excel."""

    # [locked] Step 1: bekukan baris header & aktifkan auto filter.
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions

    # [locked] Step 2: sembunyikan kolom snapshot nama artis
    # untuk kebutuhan validasi import.
    for column_index, cell in enumerate(ws[1], start=1):
        if cell.value == "Nama Artis Asli":
            column_letter = get_column_letter(column_index)
            ws.column_dimensions[column_letter].hidden = True

    # [locked] Step 3: format header (font tebal & fill warna).
    for cell in ws[1]:
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL

    # [locked] Step 4: sesuaikan lebar kolom otomatis.
    auto_width(ws)


# ==========================================================
# [locked] HELPER: _workbook_to_bytes(wb)
# ==========================================================
# Keterangan fungsi:
# Menyimpan workbook ke buffer memori (BytesIO) dan
# mengembalikan posisi pointer ke awal agar bisa dibaca
# oleh StreamingResponse.
# ==========================================================

def _workbook_to_bytes(wb: Workbook) -> BytesIO:
    """Menyimpan workbook ke buffer memori."""

    # [locked] Step 1: siapkan buffer dan simpan workbook.
    output = BytesIO()
    wb.save(output)

    # [locked] Step 2: reset pointer ke awal buffer.
    output.seek(0)

    # [locked] Step 3: kembalikan buffer.
    return output


# ==========================================================
# [locked] FUNGSI UTAMA: export_channel_excel(songs, channel_name=None)
# ==========================================================
# Keterangan fungsi:
# Membuat workbook Excel untuk satu channel (satu sheet "Songs")
# berdasarkan daftar lagu yang diberikan.
# ==========================================================

def export_channel_excel(songs, channel_name=None) -> BytesIO:
    """Membuat workbook Excel untuk satu channel."""

    # [locked] Step 1: buat workbook & ambil sheet aktif.
    wb = Workbook()
    ws = wb.active
    ws.title = "Songs"

    # [locked] Step 2: isi sheet dengan header & data lagu.
    _append_song_rows(ws, songs)

    # [locked] Step 3: konversi workbook ke buffer bytes.
    return _workbook_to_bytes(wb)


# ==========================================================
# [locked] HELPER: _make_unique_sheet_name(channel_name, used_names)
# ==========================================================
# Keterangan fungsi:
# Membuat nama sheet yang valid (tanpa karakter ilegal,
# maksimal 31 karakter) dan unik terhadap used_names.
# ==========================================================

def _make_unique_sheet_name(channel_name, used_names: set[str]) -> str:
    """Membuat nama worksheet yang valid dan unik."""

    # [locked] Step 1: definisikan karakter ilegal untuk nama sheet.
    invalid_characters = set('[]:*?/\\')

    # [locked] Step 2: bersihkan nama dari karakter ilegal dan
    # tanda kutip di ujung, lalu potong maksimal 31 karakter.
    root = "".join(
        character
        for character in str(channel_name)
        if character not in invalid_characters
    ).strip("'")

    # [locked] Step 3: fallback "Channel" jika nama kosong.
    root = root[:31] or "Channel"
    sheet_name = root
    counter = 2

    # [locked] Step 4: pastikan nama unik (case-insensitive),
    # tambahkan suffix _N jika sudah dipakai.
    while sheet_name.casefold() in used_names:
        suffix = f"_{counter}"
        sheet_name = f"{root[:31 - len(suffix)]}{suffix}"
        counter += 1

    # [locked] Step 5: catat nama yang sudah dipakai (lowercase).
    used_names.add(sheet_name.casefold())

    # [locked] Step 6: kembalikan nama sheet final.
    return sheet_name


# ==========================================================
# [locked] FUNGSI UTAMA: export_all_channels_excel(songs)
# ==========================================================
# Keterangan fungsi:
# Membuat workbook Excel dengan satu sheet SUMMARY berisi
# ringkasan per channel, lalu satu sheet per channel berisi
# daftar lagunya.
# ==========================================================

def export_all_channels_excel(songs) -> BytesIO:
    """Membuat workbook Excel dengan worksheet terpisah untuk setiap channel."""

    # [locked] Step 1: buat workbook baru & hapus sheet default.
    wb = Workbook()
    wb.remove(wb.active)

    # [locked] Step 2: kelompokkan lagu berdasarkan nama channel.
    channels = defaultdict(list)

    for song in songs:
        channel_name = song.get("channel_name") or DEFAULT_CHANNEL_NAME
        channels[channel_name].append(song)

    # [locked] Step 3: buat sheet SUMMARY berisi ringkasan per channel.
    summary = wb.create_sheet(title="SUMMARY")
    summary.append(
        [
            "Channel",
            "Channel ID",
            "Total Songs",
        ]
    )

    for channel_name, items in channels.items():
        summary.append(
            [
                channel_name,
                items[0].get("channel_id"),
                len(items),
            ]
        )

    # [locked] Step 4: format sheet SUMMARY.
    _format_sheet(summary)

    # [locked] Step 5: siapkan set nama sheet terpakai ("summary").
    used_names = {"summary"}

    # [locked] Step 6: buat sheet per channel dengan nama unik,
    # lalu isi dengan header & data lagunya.
    for channel_name, items in channels.items():
        sheet_name = _make_unique_sheet_name(
            channel_name,
            used_names,
        )

        ws = wb.create_sheet(title=sheet_name)
        _append_song_rows(ws, items)

    # [locked] Step 7: konversi workbook ke buffer bytes.
    return _workbook_to_bytes(wb)


# ==========================================================
# [locked] HELPER: auto_width(ws)
# ==========================================================
# Keterangan fungsi:
# Menyesuaikan lebar tiap kolom berdasarkan panjang konten
# terpanjang, dibatasi MAX_COLUMN_WIDTH.
# ==========================================================

def auto_width(ws) -> None:
    """Menyesuaikan lebar kolom berdasarkan panjang konten."""

    # [locked] Step 1: iterasi setiap kolom di worksheet.
    for column in ws.columns:
        # [locked] Step 2: hitung panjang maksimum isi kolom.
        max_length = max(
            (
                len(str(cell.value))
                for cell in column
                if cell.value is not None
            ),
            default=0,
        )

        # [locked] Step 3: dapatkan huruf kolom (A, B, C, ...).
        column_letter = get_column_letter(column[0].column)

        # [locked] Step 4: set lebar kolom (max_length + 3),
        # dibatasi MAX_COLUMN_WIDTH.
        ws.column_dimensions[column_letter].width = min(
            max_length + 3,
            MAX_COLUMN_WIDTH,
        )
