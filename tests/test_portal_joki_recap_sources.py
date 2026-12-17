import unittest
from unittest.mock import patch

from app.portal_joki.repositories.recaps import (
    joki_repository,
    kloter_repository,
    summary_repository,
)
from app.portal_joki.repositories.recaps.recap_repository import RekapRepository


class RecapSourceContractTests(unittest.TestCase):
    def assert_assignment_source(self, sql):
        normalized = " ".join(sql.lower().split())
        self.assertIn("portal_joki_penugasan p", normalized)
        self.assertNotIn("from catatan", normalized)
        self.assertNotIn("join catatan", normalized)
        self.assertIn(
            "p.target_judul * (p.absen_akhir - p.absen_awal + 1)",
            normalized,
        )
        self.assertIn("j.harga_per_judul", normalized)

    def test_summary_queries_use_assignments_and_joki_prices(self):
        with patch.object(summary_repository, "fetch_one", return_value={}) as fetch:
            for call in (
                RekapRepository.get_today,
                lambda: RekapRepository.get_total_harian("2026-12-06"),
            ):
                with self.subTest(call=call):
                    fetch.reset_mock()
                    call()
                    self.assert_assignment_source(fetch.call_args.args[0])

    def test_joki_recap_uses_assignments_and_preserves_zero_activity_rows(self):
        with patch.object(joki_repository, "fetch_all", return_value=[]) as fetch:
            RekapRepository.get_rekap_joki("2026-12-06")

        sql = fetch.call_args.args[0]
        normalized = " ".join(sql.lower().split())
        self.assert_assignment_source(sql)
        self.assertIn("left join portal_joki_penugasan p", normalized)
        self.assertIn("count(p.id)", normalized)
        self.assertEqual(fetch.call_args.args[1], ["2026-12-06"])

    def test_kloter_recap_uses_assignments_and_preserves_zero_activity_rows(self):
        with patch.object(kloter_repository, "fetch_all", return_value=[]) as fetch:
            RekapRepository.get_rekap_kloter(tanggal="2026-12-06")

        sql = fetch.call_args.args[0]
        normalized = " ".join(sql.lower().split())
        self.assert_assignment_source(sql)
        self.assertIn("left join portal_joki_penugasan p", normalized)
        self.assertIn("count(p.id)", normalized)
        self.assertEqual(fetch.call_args.args[1], ["2026-12-06"])


if __name__ == "__main__":
    unittest.main()
