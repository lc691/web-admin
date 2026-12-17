import logging
import unittest

from app.portal_joki.services.calendar.calendar_service import CalendarService


logging.disable(logging.CRITICAL)


class CalendarStatisticsTests(unittest.TestCase):
    @staticmethod
    def _day(
        *,
        day,
        total,
        pending=0,
        upload=0,
        revisi=0,
        selesai=0,
        holiday=False,
        padding=False,
        priority="normal",
    ):
        return {
            "day": day,
            "tanggal": f"2026-12-{day:02d}" if not padding else None,
            "total_tasks": total,
            "pending": pending,
            "upload": upload,
            "revisi": revisi,
            "selesai": selesai,
            "is_holiday": holiday,
            "is_padding": padding,
            "is_empty": total == 0,
            "priority": priority,
        }

    def test_month_summary_excludes_padding_from_all_statistics(self):
        actual_first = self._day(
            day=1,
            total=2,
            pending=1,
            upload=1,
        )
        actual_second = self._day(
            day=2,
            total=3,
            revisi=1,
            selesai=2,
            holiday=True,
            priority="high",
        )
        padding = self._day(
            day=99,
            total=100,
            pending=100,
            upload=100,
            revisi=100,
            selesai=100,
            holiday=True,
            padding=True,
            priority="critical",
        )

        stats = CalendarService._build_month_summary(
            [[actual_first, actual_second, padding, None]]
        )

        self.assertEqual(stats["total_days"], 2)
        self.assertEqual(stats["total_tasks"], 5)
        self.assertEqual(stats["pending"], 1)
        self.assertEqual(stats["upload"], 1)
        self.assertEqual(stats["revisi"], 1)
        self.assertEqual(stats["selesai"], 2)
        self.assertEqual(stats["holiday"], 1)
        self.assertEqual(stats["active_day"], 2)
        self.assertEqual(stats["empty_day"], 0)
        self.assertEqual(stats["busy_day"], 1)
        self.assertEqual(stats["avg_task"], 2.5)
        self.assertEqual(stats["max_task"], 3)
        self.assertEqual(stats["min_task"], 2)
        self.assertEqual(stats["completion"], 40)
        self.assertEqual(stats["busiest_day"]["day"], 2)


if __name__ == "__main__":
    unittest.main()
