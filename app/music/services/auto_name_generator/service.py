from __future__ import annotations

from app.music.repositories.auto_name_generator import AutoNameGeneratorRepository
from .generator import NameGenerator


class AutoNameGeneratorService:
    @staticmethod
    def generate(cursor, *, count: int, gender: str = "ALL", genre: str = "ALL") -> dict:
        # Read-only database access. No INSERT/UPDATE/DELETE is executed.
        titles = AutoNameGeneratorRepository.existing_titles(cursor)
        artists = AutoNameGeneratorRepository.existing_artists(cursor)
        results = NameGenerator.generate(count, gender, genre, titles, artists)
        return {
            "items": results,
            "count": len(results),
            "gender": gender,
            "genre": genre,
            "existing_titles_checked": len(titles),
            "existing_artists_checked": len(artists),
        }
