import unittest
from contextlib import ExitStack
from unittest.mock import patch

import app.music.services.auto_name_generator.generator as generator_module
from app.music.services.auto_name_generator.generator import (
    GenerationError,
    NameGenerator,
)
from app.music.services.auto_name_generator.normalizer import normalize_name
from app.music.services.auto_name_generator.service import AutoNameGeneratorService


class NoShuffle:
    def shuffle(self, values):
        return None


def configure_small_wordbanks(
    stack,
    *,
    adjectives=("Golden", "Neon"),
    nouns=("Hearts", "Lights"),
    first_names=("Amelia", "Olivia"),
    middle_names=("Rose",),
    last_names=("Carter", "Bennett"),
):
    stack.enter_context(patch.object(generator_module.secrets, "SystemRandom", NoShuffle))
    stack.enter_context(
        patch.dict(generator_module.words.GENRE_ADJECTIVES, {"POP": list(adjectives)})
    )
    stack.enter_context(
        patch.dict(generator_module.words.GENRE_EXTRA_ADJECTIVES, {"POP": []})
    )
    stack.enter_context(
        patch.dict(generator_module.words.GENRE_NOUNS, {"POP": list(nouns)})
    )
    stack.enter_context(patch.dict(generator_module.words.GENRE_EXTRA_NOUNS, {"POP": []}))
    stack.enter_context(patch.object(generator_module.words, "FIRST_NAMES_P", list(first_names)))
    stack.enter_context(patch.object(generator_module.words, "MIDDLE_NAMES_P", list(middle_names)))
    stack.enter_context(patch.object(generator_module.words, "LAST_NAMES", list(last_names)))


class AutoNameGeneratorTests(unittest.TestCase):
    def setUp(self):
        self.patches = ExitStack()
        self.addCleanup(self.patches.close)

    def test_generate_returns_exact_count_of_valid_unique_names(self):
        configure_small_wordbanks(self.patches)

        items = NameGenerator.generate(2, "P", "POP", set(), set())

        self.assertEqual(len(items), 2)
        self.assertTrue(all(len(normalize_name(item["title"]).split()) == 2 for item in items))
        self.assertTrue(all(len(normalize_name(item["artist"]).split()) >= 3 for item in items))
        self.assertEqual(len({normalize_name(item["title"]) for item in items}), 2)
        self.assertEqual(len({normalize_name(item["artist"]) for item in items}), 2)

    def test_generate_rejects_title_candidate_that_is_not_exactly_two_words(self):
        configure_small_wordbanks(self.patches, adjectives=(), nouns=("Hearts",))
        self.patches.enter_context(
            patch.dict(
                generator_module.words.GENRE_EXTRA_ADJECTIVES,
                {"POP": ["Two Words"]},
            )
        )

        with self.assertRaisesRegex(
            GenerationError, r"judul.*diminta 1.*tersedia 0"
        ):
            NameGenerator.generate(1, "P", "POP", set(), set())

    def test_generate_rejects_artist_candidate_with_fewer_than_three_words(self):
        configure_small_wordbanks(
            self.patches,
            adjectives=("Golden",),
            nouns=("Hearts",),
            first_names=("Amelia",),
            middle_names=("",),
            last_names=("Carter",),
        )

        with self.assertRaisesRegex(
            GenerationError, r"artis.*diminta 1.*tersedia 0"
        ):
            NameGenerator.generate(1, "P", "POP", set(), set())

    def test_generate_reports_title_shortage_without_partial_results(self):
        configure_small_wordbanks(
            self.patches, adjectives=("Golden",), nouns=("Hearts",)
        )

        with self.assertRaisesRegex(
            GenerationError, r"judul.*diminta 2.*tersedia 1"
        ):
            NameGenerator.generate(2, "P", "POP", set(), set())

    def test_generate_reports_artist_shortage_without_partial_results(self):
        configure_small_wordbanks(
            self.patches,
            adjectives=("Golden", "Neon"),
            nouns=("Hearts",),
            first_names=("Amelia",),
            middle_names=("Rose",),
            last_names=("Carter",),
        )

        with self.assertRaisesRegex(
            GenerationError, r"artis.*diminta 2.*tersedia 1"
        ):
            NameGenerator.generate(2, "P", "POP", set(), set())

    def test_service_keeps_existing_database_duplicate_checks_read_only(self):
        configure_small_wordbanks(
            self.patches,
            adjectives=("Golden", "Neon"),
            nouns=("Hearts", "Lights"),
            first_names=("Amelia", "Olivia"),
            middle_names=("Rose",),
            last_names=("Carter",),
        )

        class FakeCursor:
            def __init__(self):
                self.sql = ""
                self.executed = []

            def execute(self, sql):
                self.sql = sql
                self.executed.append(sql)

            def fetchall(self):
                if "public.songs" in self.sql:
                    return [("golden hearts",)]
                if "public.artists" in self.sql:
                    return [("amelia rose carter",)]
                raise AssertionError("Unexpected repository query")

        cursor = FakeCursor()
        result = AutoNameGeneratorService.generate(
            cursor, count=1, gender="P", genre="POP"
        )

        self.assertEqual(result["count"], 1)
        self.assertEqual(result["existing_titles_checked"], 1)
        self.assertEqual(result["existing_artists_checked"], 1)
        self.assertNotEqual(normalize_name(result["items"][0]["title"]), "golden hearts")
        self.assertNotEqual(
            normalize_name(result["items"][0]["artist"]), "amelia rose carter"
        )
        self.assertEqual(len(cursor.executed), 2)
        self.assertTrue(
            all(sql.lstrip().upper().startswith("SELECT") for sql in cursor.executed)
        )


if __name__ == "__main__":
    unittest.main()
