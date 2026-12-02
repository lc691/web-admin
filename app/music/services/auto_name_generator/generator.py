from __future__ import annotations

import secrets
from collections.abc import Set

from . import wordbanks as words
from .normalizer import normalize_name


class GenerationError(RuntimeError):
    pass


def _title_score(first: str, second: str, genre: str, curated: set[tuple[str, str]]) -> int:
    """Deterministic quality heuristic, not an LLM or a claim of semantic understanding."""
    score = 78
    if (first, second) in curated:
        score += 10
    if first.casefold() in {"silent", "golden", "midnight", "velvet", "electric", "crystal",
                            "broken", "fading", "lonely", "eternal", "ocean", "neon"}:
        score += 4
    if second.casefold() in {"hearts", "dreams", "memories", "lights", "echoes", "freedom",
                             "rhythm", "paradise", "horizon", "sunrise", "shadows", "melody"}:
        score += 4
    if len(first) > 11 or len(second) > 13:
        score -= 3
    if first.casefold() == second.casefold():
        score -= 30
    return min(100, max(0, score))


class NameGenerator:
    """Genre-aware hybrid generator: curated pairings + controlled vocabulary + scoring."""

    @staticmethod
    def generate(count: int, gender: str, genre: str,
                 existing_titles: Set[str], existing_artists: Set[str]) -> list[dict[str, str]]:
        if gender not in {"ALL", "P", "L"}:
            raise ValueError("Gender harus ALL, P, atau L.")
        if genre not in words.GENRE_LABELS:
            raise ValueError("Genre tidak dikenal.")

        used_titles = {normalize_name(v) for v in existing_titles}
        used_artists = {normalize_name(v) for v in existing_artists}
        rng = secrets.SystemRandom()

        genres = list(words.GENRE_PAIRS) if genre == "ALL" else [genre]
        candidates: dict[str, tuple[str, str, str, int]] = {}
        for current_genre in genres:
            curated = set(words.GENRE_PAIRS[current_genre])
            firsts = words.GENRE_ADJECTIVES[current_genre] + words.GENRE_EXTRA_ADJECTIVES[current_genre]
            seconds = words.GENRE_NOUNS[current_genre] + words.GENRE_EXTRA_NOUNS[current_genre]
            for first in firsts:
                for second in seconds:
                    title = f"{first} {second}"
                    normalized_title = normalize_name(title)
                    if len(normalized_title.split()) != 2:
                        continue
                    key = normalized_title
                    score = _title_score(first, second, current_genre, curated)
                    if score >= 78 and key not in used_titles:
                        candidates[key] = (title, first, second, score)

        title_pool = list(candidates.values())
        rng.shuffle(title_pool)
        if len(title_pool) < count:
            raise GenerationError(
                f"Stok judul unik genre {words.GENRE_LABELS[genre]} tidak mencukupi: "
                f"diminta {count}, tersedia {len(title_pool)} kandidat valid "
                "setelah pengecekan duplikasi database."
            )

        first_pool: list[tuple[str, str, list[str]]] = []
        if gender in {"ALL", "P"}:
            first_pool.extend((name, "P", words.MIDDLE_NAMES_P) for name in words.FIRST_NAMES_P)
        if gender in {"ALL", "L"}:
            first_pool.extend((name, "L", words.MIDDLE_NAMES_L) for name in words.FIRST_NAMES_L)

        artist_pool: list[tuple[str, str]] = []
        # Build a finite randomized pool so the function never loops indefinitely.
        for first, marker, middles in first_pool:
            for middle in middles:
                for last in words.LAST_NAMES:
                    candidate = f"{first} {middle} {last}"
                    if len(normalize_name(candidate).split()) >= 3:
                        artist_pool.append((candidate, marker))
        rng.shuffle(artist_pool)

        available_artist_keys = {
            normalize_name(candidate)
            for candidate, _marker in artist_pool
            if normalize_name(candidate) not in used_artists
        }
        if len(available_artist_keys) < count:
            raise GenerationError(
                f"Stok artis unik tidak mencukupi: diminta {count}, "
                f"tersedia {len(available_artist_keys)} kandidat valid "
                "setelah pengecekan duplikasi database."
            )

        results: list[dict[str, str]] = []
        artist_index = 0
        for title, _first_word, _second_word, score in title_pool:
            selected_artist = None
            while artist_index < len(artist_pool):
                candidate, marker = artist_pool[artist_index]
                artist_index += 1
                candidate_key = normalize_name(candidate)
                if candidate_key not in used_artists:
                    selected_artist = (candidate, marker, candidate_key)
                    break
            if selected_artist is None:
                break

            artist, marker, artist_key = selected_artist
            title_key = normalize_name(title)
            if title_key in used_titles:
                continue
            used_titles.add(title_key)
            used_artists.add(artist_key)
            results.append({
                "title": title, "artist": artist, "gender": marker,
                "genre": words.GENRE_LABELS[genre] if genre != "ALL" else "Mixed",
                "score": score,
                "formatted": f"{title} - {artist} - {marker}",
            })
            if len(results) >= count:
                break

        if len(results) != count:
            raise GenerationError(
                f"Stok artis unik tidak mencukupi: diminta {count}, "
                f"tersedia {len(available_artist_keys)} kandidat valid, "
                f"berhasil dibuat {len(results)}."
            )
        return results
