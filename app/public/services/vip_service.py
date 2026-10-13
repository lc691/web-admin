"""
VIP Service
===========

Service layer untuk operasi VIP pada public website Dracin.
"""

from typing import Any, Dict, List, Optional

from app.public.repositories.vip_repository import VIPRepository
from app.public.services.base_service import BaseService


class VIPService(BaseService):
    """Service untuk operasi VIP."""

    def __init__(self) -> None:
        super().__init__()

        self.vip_repository = VIPRepository()

    # ==========================================================
    # VIP PACKAGES
    # ==========================================================

    def get_vip_packages(self) -> List[Dict[str, Any]]:
        """
        Mengambil paket VIP aktif.

        Data dari repository dinormalisasi sebelum
        dikirim ke layer route/template.
        """

        try:
            packages = self.vip_repository.get_vip_packages()

            return [
                self.normalize_vip_package(package)
                for package in packages
            ]

        except Exception as exc:
            self._log.error(
                f"[VIPService] get_vip_packages error: {exc}",
                exc_info=True,
            )
            return []

    # ==========================================================
    # USER VIP STATUS
    # ==========================================================

    def get_user_vip_status(
        self,
        user_id: int,
    ) -> Optional[Dict[str, Any]]:
        """
        Mengambil status VIP seorang user.
        """

        try:
            return self.vip_repository.get_user_vip_status(
                user_id
            )

        except Exception as exc:
            self._log.error(
                f"[VIPService] get_user_vip_status error: {exc}",
                exc_info=True,
            )
            return None

    # ==========================================================
    # VIP HISTORY
    # ==========================================================

    def get_vip_history(
        self,
        user_id: int,
    ) -> List[Dict[str, Any]]:
        """
        Mengambil riwayat VIP seorang user.
        """

        try:
            return self.vip_repository.get_vip_history(
                user_id
            )

        except Exception as exc:
            self._log.error(
                f"[VIPService] get_vip_history error: {exc}",
                exc_info=True,
            )
            return []
