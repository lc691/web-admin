"""Review use cases and query facade shared by Admin adapters."""
from typing import Optional

from app.portal_joki.repositories.assignments.assignment_repository import PenugasanRepository
from app.portal_joki.repositories.reviews.review_repository import ReviewRepository
from app.portal_joki.repositories.reviews.review_transaction_repository import create_review_and_update_status
from app.portal_joki.repositories.uploads.upload_repository import UploadRepository
from app.portal_joki.modules.notifications.service import NotificationFeatureService as NotificationService
from app.portal_joki.services.reviews.comment_service import CommentService
from app.utils.logger import log


class ReviewFeatureService:
    @staticmethod
    def _plain_rows(rows):
        """Copy psycopg row mappings before presentation adds derived fields."""
        return [dict(row) for row in (rows or [])]

    @staticmethod
    def process_cycle(
        *,
        penugasan_id: int,
        nomor: int,
        review_status: int,
        assignment_status: int,
        komentar: Optional[str] = None,
        reviewed_by: str = "admin",
        require_upload: bool = True,
    ):
        review_id, error = create_review_and_update_status(
            penugasan_id=penugasan_id,
            nomor=nomor,
            review_status=review_status,
            assignment_status=assignment_status,
            komentar=(komentar.strip() if komentar else None),
            reviewed_by=reviewed_by,
            require_upload=require_upload,
        )
        if error:
            return review_id, error

        if review_status in (1, 2):
            try:
                assignment = PenugasanRepository.get(penugasan_id)
                joki_id = (assignment or {}).get("joki_id")
                if joki_id:
                    if review_status == 1:
                        NotificationService.notify_approval(
                            assignment_id=penugasan_id,
                            review_id=review_id,
                            joki_id=int(joki_id),
                        )
                    else:
                        NotificationService.notify_revision(
                            assignment_id=penugasan_id,
                            review_id=review_id,
                            joki_id=int(joki_id),
                            komentar=komentar.strip() if komentar else None,
                        )
            except Exception:
                log.exception("Gagal mengirim notifikasi hasil review")
        return review_id, None

    @staticmethod
    def update_comment(**values):
        return CommentService.execute(**values)

    @staticmethod
    def get_pending_uploads(
        limit: int = 50,
        offset: int = 0,
        penugasan_id: Optional[int] = None,
    ):
        return ReviewFeatureService._plain_rows(
            ReviewRepository.get_pending_uploads(
                limit=limit,
                offset=offset,
                penugasan_id=penugasan_id,
            )
        )

    @staticmethod
    def count_pending_uploads(penugasan_id: Optional[int] = None) -> int:
        return ReviewRepository.count_pending_uploads(penugasan_id=penugasan_id)

    @staticmethod
    def get_by_status(status: int, limit: int = 50, offset: int = 0):
        return ReviewFeatureService._plain_rows(
            ReviewRepository.get_by_status(status=status, limit=limit, offset=offset)
        )

    @staticmethod
    def get_review(review_id: int):
        return ReviewRepository.get(review_id)

    @staticmethod
    def get_assignment(penugasan_id: int):
        return PenugasanRepository.get(penugasan_id)

    @staticmethod
    def get_upload_by_cycle(*, penugasan_id: int, nomor: int):
        return UploadRepository.get_by_cycle(penugasan_id=penugasan_id, nomor=nomor)

    @staticmethod
    def get_history(penugasan_id: int, limit: Optional[int] = None):
        return ReviewFeatureService._plain_rows(
            ReviewRepository.get_history(penugasan_id, limit)
        )

    @staticmethod
    def get_counter(penugasan_id: int):
        return ReviewRepository.get_counter(penugasan_id)

    @staticmethod
    def count_reviews(status: Optional[int] = None) -> int:
        return ReviewRepository.count(status=status)

    @staticmethod
    def get_stats(penugasan_id: Optional[int] = None):
        if penugasan_id:
            return ReviewFeatureService.get_counter(penugasan_id)
        return {
            "total": ReviewFeatureService.count_reviews(),
            "approved": ReviewFeatureService.count_reviews(status=1),
            "revision": ReviewFeatureService.count_reviews(status=2),
            "rejected": ReviewFeatureService.count_reviews(status=3),
        }
