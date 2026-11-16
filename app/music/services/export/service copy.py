"""
Export Service
==============

Business orchestration untuk proses export playlist.

Flow:
1. Validate label dan request
2. Hitung target berdasarkan label terpilih
3. Hitung target_unique berdasarkan duplicate
4. Cek batch dan validasi konfigurasi
5. Load existing batch atau create new batch
6. Duplicate songs
7. Format TXT
8. Return TXT
"""

from __future__ import annotations

import random

from app.music.repositories.export.batches import (
    complete_export_batch,
    create_export_batch,
    create_export_batch_items,
    get_export_batch_by_day,
    replace_export_batch_items,
)

from app.music.repositories.export.songs import (
    get_available_songs,
    get_exported_songs,
)
from app.music.repositories.export.statistics import (
    export_exists,
    get_remaining_song_count,
)
from app.music.repositories.export.types import ExportMode
from app.music.repositories.export.usage import (
    reset_song_usage,
    save_song_usage,
)



from .status import get_status
from .duplicate import duplicate_songs
from app.music.services.export.formatter import (
    build_txt,
    build_testing_txt,
)

from .selector import (
    LABEL_GROUPS,
    calculate_target,
    select_songs,
)
from .validators import (
    calculate_target_unique,
    validate_export_request,
)


# ==========================================================
# NORMALIZE LABELS
# ==========================================================


def normalize_selected_labels(
    selected_labels: list[str],
) -> list[str]:
    """
    Validasi label dan susun sesuai urutan konfigurasi.
    """

    labels = {
        label.strip().upper()
        for label in selected_labels
        if label.strip()
    }

    if not labels:
        raise ValueError(
            "Pilih minimal satu label untuk export."
        )

    unknown_labels = labels - LABEL_GROUPS.keys()

    if unknown_labels:
        raise ValueError(
            f"Label tidak dikenal: {sorted(unknown_labels)}"
        )

    return [
        label
        for label in LABEL_GROUPS
        if label in labels
    ]


# ==========================================================
# EXPORT
# ==========================================================


def export(
    *,
    day: int,
    mode: ExportMode,
    selected_labels: list[str],
    duplicate: int,
    channel_limit: int,
    excluded_channels: list[int] | None = None,
    testing: bool = False,
) -> str:
    """
    Export playlist berdasarkan label terpilih.

    testing=False:
        Export normal, membuat batch jika belum tersedia,
        kemudian menerapkan duplikasi.

    testing=True:
        Membaca batch yang sudah tersimpan.
        Tidak membuat batch baru, tidak menggandakan lagu,
        dan tidak mengubah batch maupun song_usage.
    """

    excluded_channels = excluded_channels or []

    # ======================================================
    # EXPORT TESTING
    # ======================================================
    if testing:
        if not export_exists(day, mode):
            raise ValueError(
                f"Batch Day {day} dengan mode '{mode}' "
                "belum tersedia. Jalankan Export Playlist "
                "terlebih dahulu."
            )

        songs = load_existing_batch(
            day=day,
            mode=mode,
            selected_labels=None,
            testing=True,
        )

        if not songs:
            raise ValueError(
                f"Batch Day {day} tidak memiliki lagu "
                "untuk Export Testing."
            )

        return build_testing_txt(songs)

    # ======================================================
    # EXPORT NORMAL
    # ======================================================
    selected_labels = normalize_selected_labels(
        selected_labels
    )

    target = calculate_target(selected_labels)

    validate_export_request(
        day=day,
        mode=mode,
        target=target,
        duplicate=duplicate,
        channel_limit=channel_limit,
    )

    target_unique = calculate_target_unique(
        target=target,
        duplicate=duplicate,
    )

    if export_exists(day, mode):
        songs = load_existing_batch(
            day=day,
            mode=mode,
            selected_labels=selected_labels,
        )
    else:
        songs = create_new_batch(
            day=day,
            mode=mode,
            target_unique=target_unique,
            target=target,
            duplicate=duplicate,
            channel_limit=channel_limit,
            excluded_channels=excluded_channels,
            selected_labels=selected_labels,
        )

    songs = duplicate_songs(
        songs,
        target=target,
        duplicate=duplicate,
    )

    return build_txt(
        songs,
        selected_labels=selected_labels,
    )

def load_existing_batch(
    *,
    day: int,
    mode: ExportMode,
    selected_labels: list[str] | None = None,
    testing: bool = False,
):
    """
    Load batch yang sudah ada.

    Normal:
    - Validasi konfigurasi label.
    - Ganti lagu yang statusnya tidak sesuai mode.
    - Pertahankan perilaku normal.

    Testing:
    - Ambil seluruh lagu dari batch.
    - Abaikan filter label.
    - Tidak melakukan replacement.
    - Tidak mengubah batch atau song_usage.
    - Tidak mengacak urutan lagu.
    """

    batch = get_export_batch_by_day(day, mode)

    if batch is None:
        raise ValueError(
            f"Batch hari {day} mode {mode} tidak ditemukan."
        )

    songs = get_exported_songs(batch["id"])

    # ======================================================
    # TESTING: READ ONLY, SELURUH LAGU BATCH
    # ======================================================
    if testing:
        unique_songs = []
        seen_ids = set()

        for song in songs:
            song_id = song.get("song_id", song.get("id"))

            if song_id is not None:
                if song_id in seen_ids:
                    continue

                seen_ids.add(song_id)

            unique_songs.append(song)

        return unique_songs

    # ======================================================
    # NORMAL: VALIDASI LABEL
    # ======================================================
    existing_labels = batch.get("selected_labels") or []

    if existing_labels != (selected_labels or []):
        raise ValueError(
            f"Batch hari {day} mode {mode} memiliki "
            f"konfigurasi label berbeda. "
            f"Label batch: "
            f"{existing_labels or 'belum dikonfigurasi'}. "
            f"Label yang dipilih: {selected_labels}. "
            f"Hapus batch lama sebelum membuat konfigurasi baru."
        )

    # ======================================================
    # NORMAL: TENTUKAN STATUS VALID BERDASARKAN MODE
    # ======================================================
    expected_status = {
        "normal": "live",
        "clean": "live",
        "blacklist": "live",
        "topic": "topic",
        "no_ads": "no_ads",
    }.get(mode)

    if expected_status is None:
        raise ValueError(
            f"Mode export tidak dikenal: {mode}"
        )

    # ======================================================
    # NORMAL: REPLACEMENT LAGU DENGAN STATUS TIDAK SESUAI
    # ======================================================
    invalid_songs = [
        song for song in songs
        if song["status"] != expected_status
    ]

    if invalid_songs:
        replacement_count = len(invalid_songs)

        stock_songs = get_available_songs(
            mode=mode,
            exclude_channel_ids=(
                batch.get("excluded_channels") or []
            ),
        )

        if len(stock_songs) < replacement_count:
            raise ValueError(
                f"Stock {expected_status.upper()} tidak cukup "
                f"untuk replacement. "
                f"Dibutuhkan {replacement_count}, "
                f"tersedia {len(stock_songs)}."
            )

        replacements = [
            (old_song["order_index"], new_song)
            for old_song, new_song in zip(
                invalid_songs,
                stock_songs[:replacement_count],
            )
        ]

        replace_export_batch_items(
            batch_id=batch["id"],
            replacements=replacements,
            mode=mode,
            day=day,
        )

        replacement_map = {
            order_index: song
            for order_index, song in replacements
        }

        songs = [
            replacement_map.get(
                song["order_index"],
                song,
            )
            for song in songs
        ]

    random.shuffle(songs)

    return songs

# ==========================================================
# CREATE NEW
# ==========================================================


def create_new_batch(
    *,
    day: int,
    mode: ExportMode,
    target_unique: int,
    target: int,
    duplicate: int,
    channel_limit: int,
    excluded_channels: list[int],
    selected_labels: list[str],
):
    """
    Create batch baru berdasarkan label terpilih.
    """

    remaining = get_remaining_song_count(
        mode,
    )

    if remaining < target_unique:
        reset_song_usage(mode)

    songs = get_available_songs(
        mode=mode,
        exclude_channel_ids=excluded_channels,
    )

    selected = select_songs(
        songs,
        target=target_unique,
        preferred_channel_limit=channel_limit,
    )

    if len(selected) < target_unique:
        raise ValueError(
            f"Lagu tersedia tidak cukup. "
            f"Target unik: {target_unique}, "
            f"tersedia: {len(selected)}."
        )

    save_song_usage(
        selected,
        mode,
        day,
    )

    batch_id = create_export_batch(
        day=day,
        mode=mode,
        target=target,
        duplicate=duplicate,
        channel_limit=channel_limit,
        selected_unique=len(selected),
        excluded_channels=excluded_channels,
        selected_labels=selected_labels,
    )

    create_export_batch_items(
        batch_id,
        selected,
    )

    complete_export_batch(
        batch_id,
    )

    return selected


# ==========================================================
# STATUS
# ==========================================================


def status(
    *,
    mode: ExportMode,
):
    """
    Return export status.
    """

    return get_status(
        mode=mode,
    )
