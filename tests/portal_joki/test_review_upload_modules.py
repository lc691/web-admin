import asyncio
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from fastapi import HTTPException

from app.portal_joki.modules.reviews.service import ReviewFeatureService
from app.portal_joki.modules.uploads.service import UploadFeatureService, UnsupportedUploadFormat


class ReviewFeatureServiceTests(unittest.TestCase):
    def test_query_rows_are_copied_before_routes_add_status_labels(self):
        class KeyRestrictedRow(dict):
            def __setitem__(self, key, value):
                if key not in self:
                    raise KeyError(key)
                return super().__setitem__(key, value)

        raw_row = KeyRestrictedRow()
        dict.update(raw_row, {"upload_id": 44, "status": 0, "tanggal": "2026-12-17"})

        with (
            patch(
                "app.portal_joki.modules.reviews.service.ReviewRepository.get_pending_uploads",
                return_value=[raw_row],
            ),
            patch(
                "app.portal_joki.modules.reviews.service.ReviewRepository.get_by_status",
                return_value=[raw_row],
            ),
            patch(
                "app.portal_joki.modules.reviews.service.ReviewRepository.get_history",
                return_value=[raw_row],
            ),
        ):
            rows = [
                ReviewFeatureService.get_pending_uploads()[0],
                ReviewFeatureService.get_by_status(1)[0],
                ReviewFeatureService.get_history(7)[0],
            ]

        for row in rows:
            with self.subTest(row=row):
                self.assertIs(type(row), dict)
                row["status_label"] = "Menunggu Review"
        self.assertNotIn("status_label", raw_row)

    def test_pending_json_endpoint_encodes_database_dates(self):
        from app.portal_joki.presentation.admin.reviews.queries import review_pending
        from datetime import date

        with (
            patch("app.portal_joki.presentation.admin.reviews.queries.require_admin"),
            patch(
                "app.portal_joki.presentation.admin.reviews.queries.ReviewFeatureService.get_pending_uploads",
                return_value=[{"tanggal": date(2026, 12, 17), "upload_id": 44}],
            ),
        ):
            response = asyncio.run(review_pending(request=object(), limit=1))

        self.assertEqual(
            json.loads(response.body)["data"],
            [{
                "tanggal": "2026-12-17",
                "upload_id": 44,
                "status_label": "Menunggu Review",
                "status_color": "secondary",
            }],
        )

    def test_revision_cycle_notifies_joki_after_transaction_success(self):
        with (
            patch(
                "app.portal_joki.modules.reviews.service.create_review_and_update_status",
                return_value=(31, None),
            ) as transaction,
            patch(
                "app.portal_joki.modules.reviews.service.PenugasanRepository.get",
                return_value={"joki_id": 9},
            ),
            patch(
                "app.portal_joki.modules.reviews.service.NotificationService.notify_revision"
            ) as notify,
        ):
            result = ReviewFeatureService.process_cycle(
                penugasan_id=7,
                nomor=2,
                review_status=2,
                assignment_status=2,
                komentar="  Perbaiki bagian ini  ",
                reviewed_by="admin",
            )
        self.assertEqual(result, (31, None))
        transaction.assert_called_once_with(
            penugasan_id=7,
            nomor=2,
            review_status=2,
            assignment_status=2,
            komentar="Perbaiki bagian ini",
            reviewed_by="admin",
            require_upload=True,
        )
        notify.assert_called_once_with(
            assignment_id=7,
            review_id=31,
            joki_id=9,
            komentar="Perbaiki bagian ini",
        )


class UploadFeatureServiceTests(unittest.TestCase):
    def test_signature_detection_accepts_raster_and_rejects_svg(self):
        self.assertEqual(
            UploadFeatureService.detect_image(b"\xff\xd8\xffdata"),
            (".jpg", "image/jpeg"),
        )
        self.assertIsNone(UploadFeatureService.detect_image(b"<svg xmlns='http://www.w3.org/2000/svg'>"))

    def test_notification_failure_keeps_database_committed_file(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            with (
                patch("app.portal_joki.modules.uploads.service.UPLOAD_DIR", Path(temp_dir)),
                patch(
                    "app.portal_joki.modules.uploads.service.UploadService.execute",
                    return_value=SimpleNamespace(
                        success=True,
                        upload_id=44,
                        message="Upload berhasil.",
                        warnings=[],
                    ),
                ) as execute,
                patch(
                    "app.portal_joki.modules.uploads.service.NotificationService.notify_upload",
                    side_effect=RuntimeError("notification unavailable"),
                ),
            ):
                result = UploadFeatureService.store_upload(
                    penugasan_id=7,
                    data=b"GIF89aimage",
                    original_filename="../../hasil.jpg",
                    catatan="",
                    joki_id=9,
                    joki_name="Joki",
                )
            stored_path = Path(execute.call_args.kwargs["file_path"])
            self.assertTrue(stored_path.is_file())
            self.assertEqual(result.upload_id, 44)
            self.assertEqual(execute.call_args.kwargs["expected_joki_id"], 9)
            self.assertTrue(any("notifikasi" in warning.lower() for warning in result.warnings))

    def test_notification_delivery_false_is_reported_after_upload_commit(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            with (
                patch("app.portal_joki.modules.uploads.service.UPLOAD_DIR", Path(temp_dir)),
                patch(
                    "app.portal_joki.modules.uploads.service.UploadService.execute",
                    return_value=SimpleNamespace(
                        success=True,
                        upload_id=45,
                        message="Upload berhasil.",
                        warnings=[],
                    ),
                ) as execute,
                patch(
                    "app.portal_joki.modules.uploads.service.NotificationService.notify_upload",
                    return_value=False,
                ),
            ):
                result = UploadFeatureService.store_upload(
                    penugasan_id=7,
                    data=b"GIF89aimage",
                    original_filename="hasil.jpg",
                    catatan="",
                    joki_id=9,
                    joki_name="Joki",
                )
            stored_path = Path(execute.call_args.kwargs["file_path"])
            self.assertTrue(stored_path.is_file())
            self.assertTrue(any("notifikasi" in warning.lower() for warning in result.warnings))

    def test_file_lookup_checks_assignment_and_storage_root(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            image_path = root / "safe.jpg"
            image_path.write_bytes(b"image")
            record = {
                "id": 44,
                "penugasan_id": 7,
                "file_path": str(image_path),
                "mime_type": "image/jpeg",
            }
            with (
                patch("app.portal_joki.modules.uploads.service.UPLOAD_DIR", root),
                patch(
                    "app.portal_joki.modules.uploads.service.UploadRepository.get",
                    return_value=record,
                ),
            ):
                found = UploadFeatureService.get_display_file(44, 7)
                wrong_assignment = UploadFeatureService.get_display_file(44, 8)
            self.assertEqual(found[0], record)
            self.assertEqual(found[1], image_path)
            self.assertIsNone(wrong_assignment)

    def test_file_lookup_rejects_inline_unsupported_mime(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            image_path = root / "active.svg"
            image_path.write_text("<svg/>", encoding="utf-8")
            record = {
                "id": 44,
                "penugasan_id": 7,
                "file_path": str(image_path),
                "mime_type": "image/svg+xml",
            }
            with (
                patch("app.portal_joki.modules.uploads.service.UPLOAD_DIR", root),
                patch(
                    "app.portal_joki.modules.uploads.service.UploadRepository.get",
                    return_value=record,
                ),
            ):
                with self.assertRaises(UnsupportedUploadFormat):
                    UploadFeatureService.get_display_file(44, 7)


class ReviewRouteRegressionTests(unittest.TestCase):
    def test_review_query_propagates_admin_authorization_error(self):
        from app.portal_joki.presentation.admin.reviews.queries import review_history

        with patch(
            "app.portal_joki.presentation.admin.reviews.queries.require_admin",
            side_effect=HTTPException(status_code=403),
        ):
            with self.assertRaises(HTTPException) as raised:
                asyncio.run(review_history(request=object(), penugasan_id=7))
        self.assertEqual(raised.exception.status_code, 403)

    def test_review_static_routes_precede_dynamic_detail_route(self):
        from app.main import app

        paths = [route.path for route in app.routes]
        dynamic_index = paths.index("/admin/portal-joki/review/{review_id}")
        for static_path in (
            "/admin/portal-joki/review/stats",
            "/admin/portal-joki/review/pending",
        ):
            with self.subTest(path=static_path):
                self.assertLess(paths.index(static_path), dynamic_index)


if __name__ == "__main__":
    unittest.main()
