import unittest
from datetime import date, datetime
from unittest.mock import patch

from app.portal_joki.modules.dashboard.service import (
    DashboardFeatureService,
    DashboardService,
)
from app.portal_joki.modules.reports.service import ReportsFeatureService
from app.portal_joki.services.dashboard.dashboard_service import (
    DashboardService as LegacyDashboardService,
)
from app.portal_joki.services.reports.monthly_report_service import (
    BulananService as LegacyBulananService,
)


class DashboardModuleTests(unittest.TestCase):
    def test_dashboard_service_is_available_through_feature_boundary(self):
        self.assertIs(DashboardService, LegacyDashboardService)
        with patch.object(DashboardService, "execute_admin", return_value="result") as execute:
            self.assertEqual(DashboardFeatureService.execute_admin(), "result")
        execute.assert_called_once_with()


class ReportsModuleTests(unittest.TestCase):
    @patch(
        "app.portal_joki.modules.reports.service.LaporanRepository.get_for_export",
        return_value=[
            {
                "tanggal": datetime(2026, 12, 15, 9, 0),
                "status": 3,
                "target_judul": "3.5",
                "joki_nama": "Nina",
                "kloter_nama": "A",
            },
            {
                "tanggal": date(2026, 12, 15),
                "status": 2,
                "target_judul": 2,
                "joki_nama": "Nina",
                "kloter_nama": "A",
            },
            {
                "tanggal": "2026-12-16",
                "status": 0,
                "target_judul": None,
                "joki_nama": None,
                "kloter_nama": None,
            },
        ],
    )
    def test_date_range_report_aggregates_status_joki_kloter_and_day(self, get_rows):
        report = ReportsFeatureService.get_date_range_report(
            date(2026, 12, 15),
            date(2026, 12, 16),
        )

        self.assertEqual(
            report["periode"],
            {"start_date": "2026-12-15", "end_date": "2026-12-16"},
        )
        self.assertEqual(report["summary"]["total_penugasan"], 3)
        self.assertEqual(report["summary"]["total_target_judul"], 5.5)
        self.assertEqual(report["summary"]["status"], {3: 1, 2: 1, 0: 1})
        self.assertEqual(report["per_joki"]["Nina"]["jumlah_penugasan"], 2)
        self.assertEqual(report["per_joki"]["Nina"]["total_target"], 5.5)
        self.assertEqual(report["per_kloter"]["A"]["jumlah_penugasan"], 2)
        self.assertEqual(report["per_hari"]["2026-12-15"]["jumlah_penugasan"], 2)
        self.assertEqual(report["per_joki"]["Tanpa Joki"]["jumlah_penugasan"], 1)
        get_rows.assert_called_once_with(date(2026, 12, 15), date(2026, 12, 16))

    def test_legacy_monthly_service_remains_available(self):
        from app.portal_joki.modules.reports.service import BulananService

        self.assertIs(BulananService, LegacyBulananService)


if __name__ == "__main__":
    unittest.main()
