"""Unit test standar untuk Review Transaction Repository."""

import unittest
from contextlib import contextmanager
from unittest.mock import patch

from app.portal_joki.repositories.reviews import (
    review_transaction_repository as repository,
)


class FakeCursor:
    def __init__(self, assignment_status=1, has_upload=True, update_rowcount=1):
        self.assignment_status = assignment_status
        self.has_upload = has_upload
        self.update_rowcount = update_rowcount
        self.rowcount = -1
        self.last_query = ""
        self.last_params = None
        self.insert_params = None
        self.update_params = None

    def execute(self, query, params=None):
        self.last_query = query.strip()
        self.last_params = params
        normalized = " ".join(query.lower().split())

        if "select id, status from portal_joki_penugasan" in normalized:
            self.result = (10, self.assignment_status)
        elif "select id from portal_joki_upload" in normalized:
            self.result = (1,) if self.has_upload else None
        elif "select id from portal_joki_review" in normalized:
            self.result = None
        elif "insert into portal_joki_review" in normalized:
            self.insert_params = params
            self.result = (123,)
        elif "update portal_joki_penugasan" in normalized:
            self.update_params = params
            self.rowcount = self.update_rowcount
        else:
            raise AssertionError(f"Query tidak dikenal: {query}")

    def fetchone(self):
        return getattr(self, "result", None)


class FakeTransaction:
    def __init__(self, cursor):
        self.cursor = cursor
        self.committed = False
        self.rolled_back = False

    @contextmanager
    def context(self, commit=False):
        try:
            yield self.cursor, None
            if commit:
                self.committed = True
        except Exception:
            self.rolled_back = True
            raise


class ReviewTransactionTests(unittest.TestCase):
    def setUp(self):
        self.cursor = FakeCursor()
        self.transaction = FakeTransaction(self.cursor)

    def _execute(
        self,
        *,
        review_status=1,
        assignment_status=3,
        require_upload=True,
        nomor=1,
    ):
        with patch.object(
            repository,
            "get_db_cursor",
            side_effect=lambda commit=False: self.transaction.context(commit),
        ):
            return repository.create_review_and_update_status(
                penugasan_id=10,
                nomor=nomor,
                review_status=review_status,
                assignment_status=assignment_status,
                komentar="Pengujian",
                reviewed_by="tester",
                require_upload=require_upload,
            )

    def test_approve_separates_review_and_assignment_status(self):
        review_id, error = self._execute(
            review_status=1,
            assignment_status=3,
        )

        self.assertIsNone(error)
        self.assertEqual(review_id, 123)
        self.assertTrue(self.transaction.committed)
        self.assertFalse(self.transaction.rolled_back)
        insert_params = self.cursor.insert_params
        update_params = self.cursor.update_params
        if insert_params is None or update_params is None:
            self.fail("Parameter INSERT/UPDATE tidak terekam")
        self.assertEqual(insert_params[2], 1)
        self.assertEqual(update_params[0], 3)

    def test_revision_separates_review_and_assignment_status(self):
        review_id, error = self._execute(
            review_status=2,
            assignment_status=2,
        )

        self.assertIsNone(error)
        self.assertEqual(review_id, 123)
        self.assertTrue(self.transaction.committed)
        insert_params = self.cursor.insert_params
        update_params = self.cursor.update_params
        if insert_params is None or update_params is None:
            self.fail("Parameter INSERT/UPDATE tidak terekam")
        self.assertEqual(insert_params[2], 2)
        self.assertEqual(update_params[0], 2)

    def test_completed_assignment_is_rejected_before_review_insert(self):
        self.cursor.assignment_status = 3

        review_id, error = self._execute()

        self.assertIsNone(review_id)
        self.assertEqual(error, "Penugasan sudah selesai.")
        self.assertIsNone(self.cursor.insert_params)

    def test_missing_upload_is_rejected_before_review_insert(self):
        self.cursor.has_upload = False

        review_id, error = self._execute()

        self.assertIsNone(review_id)
        self.assertEqual(
            error,
            "Belum ada upload untuk penugasan ini. Upload terlebih dahulu.",
        )
        self.assertIsNone(self.cursor.insert_params)

    def test_upload_check_can_be_skipped_for_an_explicit_cycle(self):
        self.cursor.has_upload = False

        review_id, error = self._execute(require_upload=False)

        self.assertIsNone(error)
        self.assertEqual(review_id, 123)
        self.assertIsNotNone(self.cursor.insert_params)

    def test_failed_assignment_update_rolls_back_transaction(self):
        self.cursor.update_rowcount = 0

        with self.assertRaises(RuntimeError):
            self._execute()

        self.assertTrue(self.transaction.rolled_back)
        self.assertFalse(self.transaction.committed)


if __name__ == "__main__":
    unittest.main()
