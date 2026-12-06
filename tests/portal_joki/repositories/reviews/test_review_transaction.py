"""Pengujian terisolasi Review Transaction Repository."""

from contextlib import contextmanager
from unittest.mock import patch

from app.portal_joki.repositories.reviews import (
    review_transaction_repository as repository,
)


class FakeCursor:
    def __init__(self, assignment_status=1, has_upload=True,
                 update_rowcount=1):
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

        elif "select exists" in normalized:
            self.result = (self.has_upload,)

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


def run_test(
    name,
    assignment_status=1,
    has_upload=True,
    update_rowcount=1,
    review_status=1,
    target_assignment_status=3,
    require_upload=True,
    expected_error=None,
):
    cursor = FakeCursor(
        assignment_status=assignment_status,
        has_upload=has_upload,
        update_rowcount=update_rowcount,
    )
    transaction = FakeTransaction(cursor)

    try:
        with patch.object(
            repository,
            "get_db_cursor",
            side_effect=lambda commit=False: transaction.context(commit),
        ):
            review_id, error = repository.create_review_and_update_status(
                penugasan_id=10,
                review_status=review_status,
                assignment_status=target_assignment_status,
                komentar="Pengujian",
                reviewed_by="tester",
                require_upload=require_upload,
            )

    except RuntimeError:
        if name != "ROLLBACK UPDATE":
            raise

        assert transaction.rolled_back, "Rollback tidak terjadi."
        assert not transaction.committed, "Transaksi tidak boleh commit."

        print(f"PASS: {name}")
        return

    assert error == expected_error, (
        f"{name}: error tidak sesuai: {error}"
    )

    if expected_error:
        assert review_id is None, (
            f"{name}: review_id seharusnya None"
        )
        assert not cursor.insert_params, (
            f"{name}: INSERT tidak seharusnya dilakukan"
        )
    else:
        assert review_id == 123, (
            f"{name}: review_id salah"
        )
        assert transaction.committed, (
            f"{name}: transaksi tidak commit"
        )

    if name == "APPROVE":
        assert cursor.insert_params[1] == 1
        assert cursor.update_params[0] == 3

    if name == "REVISI":
        assert cursor.insert_params[1] == 2
        assert cursor.update_params[0] == 2

    print(f"PASS: {name}")


if __name__ == "__main__":
    run_test(
        "APPROVE",
        review_status=1,
        target_assignment_status=3,
    )

    run_test(
        "REVISI",
        review_status=2,
        target_assignment_status=2,
    )

    run_test(
        "PENUGASAN SUDAH SELESAI",
        assignment_status=3,
        expected_error="Penugasan sudah selesai.",
    )

    run_test(
        "UPLOAD TIDAK DITEMUKAN",
        has_upload=False,
        expected_error=(
            "Belum ada upload untuk penugasan ini. "
            "Upload terlebih dahulu."
        ),
    )

    run_test(
        "ROLLBACK UPDATE",
        update_rowcount=0,
        expected_error=None,
    )
