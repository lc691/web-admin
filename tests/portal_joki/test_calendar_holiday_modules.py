import asyncio
import json
import unittest
from datetime import date
from types import SimpleNamespace
from unittest.mock import Mock, patch

from fastapi import HTTPException, Request

from app.portal_joki.modules.holidays.service import HolidayFeatureService
from app.portal_joki.presentation.admin.calendar.holiday_queries import holiday_list
from app.portal_joki.presentation.admin.holidays.queries import holiday_detail


class CalendarHolidayAdapterTests(unittest.TestCase):
    def test_calendar_holiday_endpoint_returns_rows_not_service_envelope(self):
        holidays = [
            {"tanggal": date(2026, 12, 25), "nama": "Libur Natal"},
        ]
        result = SimpleNamespace(
            success=True,
            data={
                "tahun": 2026,
                "bulan": 12,
                "data": holidays,
                "data_with_day": [],
                "total": 1,
            },
        )
        with (
            patch(
                "app.portal_joki.presentation.admin.calendar.holiday_queries.require_admin"
            ),
            patch(
                "app.portal_joki.presentation.admin.calendar.holiday_queries.HolidayService.month",
                return_value=result,
            ),
        ):
            response = asyncio.run(holiday_list(Mock(spec=Request), year=2026, month=12))

        payload = json.loads(response.body)
        self.assertEqual(payload["total"], 1)
        self.assertEqual(payload["data"], [{"tanggal": "2026-12-25", "nama": "Libur Natal"}])

    def test_holiday_read_route_preserves_authentication_error(self):
        with patch(
            "app.portal_joki.presentation.admin.holidays.queries.require_admin",
            side_effect=HTTPException(status_code=403, detail="forbidden"),
        ):
            with self.assertRaises(HTTPException) as raised:
                asyncio.run(holiday_detail(Mock(spec=Request), holiday_id=3))
        self.assertEqual(raised.exception.status_code, 403)


class HolidayFeatureServiceTests(unittest.TestCase):
    def test_create_rejects_duplicate_date_without_writing(self):
        with (
            patch(
                "app.portal_joki.modules.holidays.service.HolidayRepository.exists",
                return_value=True,
            ),
            patch(
                "app.portal_joki.modules.holidays.service.HolidayRepository.create"
            ) as create,
        ):
            result = HolidayFeatureService.create(
                tanggal=date(2026, 12, 25),
                nama="Libur Natal",
            )
        self.assertFalse(result.success)
        self.assertIn("sudah menjadi hari libur", result.message)
        create.assert_not_called()


if __name__ == "__main__":
    unittest.main()
