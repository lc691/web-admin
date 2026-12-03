"""Contract tests for the nonce-store adapter (run with project test settings)."""

import hashlib
import unittest
from unittest.mock import MagicMock, patch

from app.core import preauth_nonce


class PreauthNonceStoreContractTests(unittest.TestCase):
    @patch("app.core.preauth_nonce.get_dict_cursor")
    def test_create_stores_only_sha256_digest_and_ttl(self, get_cursor):
        cursor = MagicMock()
        context = MagicMock()
        context.__enter__.return_value = (cursor, MagicMock())
        get_cursor.return_value = context

        preauth_nonce.create_preauth_nonce("raw-token", 600)

        args, kwargs = cursor.execute.call_args
        self.assertEqual(args[1][0], hashlib.sha256(b"raw-token").hexdigest())
        self.assertEqual(args[1][1], 600)
        self.assertNotIn("raw-token", args[0])

    @patch("app.core.preauth_nonce.get_dict_cursor")
    def test_consume_returns_true_only_when_delete_returns_row(self, get_cursor):
        cursor = MagicMock()
        cursor.fetchone.return_value = ("digest",)
        context = MagicMock()
        context.__enter__.return_value = (cursor, MagicMock())
        get_cursor.return_value = context

        self.assertTrue(preauth_nonce.consume_preauth_nonce("raw-token"))
        self.assertIn("DELETE FROM portal_joki_preauth_nonce", cursor.execute.call_args.args[0])

    @patch("app.core.preauth_nonce.get_dict_cursor")
    def test_consume_returns_false_when_nonce_missing_or_already_used(self, get_cursor):
        cursor = MagicMock()
        cursor.fetchone.return_value = None
        context = MagicMock()
        context.__enter__.return_value = (cursor, MagicMock())
        get_cursor.return_value = context

        self.assertFalse(preauth_nonce.consume_preauth_nonce("raw-token"))

    @patch("app.core.preauth_nonce.get_dict_cursor", side_effect=RuntimeError("db down"))
    def test_database_error_fails_closed(self, _get_cursor):
        with self.assertRaises(preauth_nonce.PreauthNonceStoreError):
            preauth_nonce.consume_preauth_nonce("raw-token")


if __name__ == "__main__":
    unittest.main()
