"""Application operations shared by assignment Admin adapters.

The existing focused services remain responsible for individual operations;
this facade is the feature boundary used by Web and Android presentation code.
"""
from app.portal_joki.repositories.auth.auth_repository import AuthRepository
from app.portal_joki.repositories.assignments.assignment_repository import PenugasanRepository
from app.portal_joki.repositories.assignments.kloter_repository import KloterRepository
from app.portal_joki.repositories.uploads.upload_repository import UploadRepository
from app.portal_joki.services.assignments.create_service import CreateService
from app.portal_joki.services.assignments.delete_service import DeleteService
from app.portal_joki.services.assignments.detail_service import DetailService
from app.portal_joki.services.assignments.list_service import ListService
from app.portal_joki.services.assignments.progress_service import ProgressService
from app.portal_joki.services.assignments.update_service import UpdateService
from app.portal_joki.modules.notifications.service import NotificationFeatureService as NotificationService

notify_status_transition = NotificationService.notify_status_transition


class AssignmentService:
    @staticmethod
    def list_all(**filters):
        return ListService.all(**filters)

    @staticmethod
    def list_by_joki(joki_id: int):
        return ListService.by_joki(joki_id)

    @staticmethod
    def count_by_status(joki_id: int):
        return PenugasanRepository.count_by_status(joki_id)

    @staticmethod
    def detail(**options):
        return DetailService.execute(**options)

    @staticmethod
    def create(**values):
        result = CreateService.execute(**values)
        if result.success:
            NotificationService.notify_assignment(
                result.penugasan_id,
                values["joki_id"],
            )
        return result

    @staticmethod
    def update(**values):
        return UpdateService.execute(**values)

    @staticmethod
    def delete(**options):
        return DeleteService.execute(**options)

    @staticmethod
    def update_status(**values):
        penugasan_id = values["penugasan_id"]
        result = ProgressService.execute(**values)
        if result.success:
            notify_status_transition(penugasan_id, result)
        return result

    @staticmethod
    def get_active_joki():
        return AuthRepository.get_active()

    @staticmethod
    def get_active_kloter():
        return KloterRepository.get_active()

    @staticmethod
    def get_next_absen(tanggal, joki_id: int):
        joki = next(
            (item for item in AuthRepository.get_active() if int(item["id"]) == joki_id),
            None,
        )
        if not joki:
            return None
        max_absen = int(joki.get("max_absen") or 4)
        return PenugasanRepository.get_next_absen(tanggal, joki_id, max_absen)

    @staticmethod
    def get_upload(upload_id: int):
        return UploadRepository.get(upload_id)
