import logging
import unittest
from datetime import date
from unittest.mock import patch

from app.portal_joki.services.calendar.calendar_service import CalendarService


logging.disable(logging.CRITICAL)


class CalendarHolidayTests(unittest.TestCase):
    @staticmethod
    def _day(result, day_number):
        for week in result.calendar:
            for day in week:
                if not day.get("is_padding") and day.get("day") == day_number:
                    return day
        raise AssertionError(f"Tanggal {day_number} tidak ditemukan dalam grid")

    def test_admin_merges_holidays_into_grid_and_month_stats(self):
        holidays = [
            {"tanggal": date(2026, 12, 25), "nama": "Libur Natal"},
            {"tanggal": "2026-12-31", "nama": "Libur Akhir Tahun"},
        ]
        with patch(
            "app.portal_joki.services.calendar.calendar_service.CalendarRepository.get_admin_month",
            return_value=[],
        ), patch(
            "app.portal_joki.services.calendar.calendar_service.CalendarRepository.get_admin_stats",
            return_value={},
        ), patch(
            "app.portal_joki.services.calendar.calendar_service.HolidayRepository.get_month",
            return_value=holidays,
        ):
            result = CalendarService.month_admin(tahun=2026, bulan=12)

        christmas = self._day(result, 25)
        year_end = self._day(result, 31)
        ordinary_day = self._day(result, 24)

        self.assertTrue(christmas["is_holiday"])
        self.assertEqual(christmas["holiday_name"], "Libur Natal")
        self.assertIn("Libur Natal", christmas["tooltip"])
        self.assertTrue(year_end["is_holiday"])
        self.assertEqual(year_end["holiday_name"], "Libur Akhir Tahun")
        self.assertFalse(ordinary_day["is_holiday"])
        self.assertEqual(result.stats["holiday"], 2)
        self.assertEqual(result.stats["total_days"], 31)

    def test_joki_merges_holidays_into_grid_and_month_stats(self):
        holidays = [
            {"tanggal": date(2026, 12, 25), "nama": "Libur Natal"},
        ]
        with patch(
            "app.portal_joki.services.calendar.calendar_service.CalendarRepository.get_month",
            return_value=[],
        ), patch(
            "app.portal_joki.services.calendar.calendar_service.CalendarRepository.get_joki_stats",
            return_value={},
        ), patch(
            "app.portal_joki.services.calendar.calendar_service.HolidayRepository.get_month",
            return_value=holidays,
        ):
            result = CalendarService.month(
                joki_id=7,
                tahun=2026,
                bulan=12,
            )

        christmas = self._day(result, 25)
        self.assertTrue(christmas["is_holiday"])
        self.assertEqual(christmas["holiday_name"], "Libur Natal")
        self.assertEqual(result.stats["holiday"], 1)


if __name__ == "__main__":
    unittest.main()
