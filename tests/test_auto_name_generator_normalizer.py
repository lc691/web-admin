import unittest

from app.music.services.auto_name_generator.normalizer import normalize_name


class NormalizerTests(unittest.TestCase):
    def test_collapses_and_trims_whitespace(self):
        self.assertEqual(normalize_name("  Neon   Hearts  "), "neon hearts")

    def test_casefolds(self):
        self.assertEqual(normalize_name("NEON HEARTS"), "neon hearts")

    def test_applies_nfkc_to_fullwidth_characters(self):
        self.assertEqual(normalize_name("Ｎｅｏｎ　Ｈｅａｒｔｓ"), "neon hearts")

    def test_none_normalizes_to_empty_string(self):
        self.assertEqual(normalize_name(None), "")


if __name__ == "__main__":
    unittest.main()
