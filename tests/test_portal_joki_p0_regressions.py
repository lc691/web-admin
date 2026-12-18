import asyncio
import json
import logging
import unittest
from contextlib import nullcontext
from datetime import date
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

from fastapi import HTTPException
from jinja2 import ChainableUndefined, Environment, FileSystemLoader, TemplateNotFound

from app.portal_joki.presentation.joki.assignments import create as create_route
from app.portal_joki.presentation.admin.reports import yearly as yearly_route


logging.disable(logging.CRITICAL)


class JokiAssignmentCreateContractTests(unittest.TestCase):
    def test_joki_role_cannot_create_assignment_through_legacy_handler(self):
        request = SimpleNamespace(
            state=SimpleNamespace(user={"role": "joki", "id": 7, "kode": "J-7"})
        )
        with (
            patch.object(
                create_route,
                "require_admin",
                side_effect=HTTPException(status_code=403),
            ),
            patch.object(create_route.AssignmentService, "create") as create,
        ):
            with self.assertRaises(HTTPException) as raised:
                asyncio.run(create_route.create_penugasan(
                    request=request, tanggal="2026-12-06", joki_id=7,
                    kloter_id=2, absen_awal=1, absen_akhir=4,
                    target_judul=100, instruksi="Instruksi pengujian yang valid",
                    deadline="2026-12-08", csrf_token="test-token",
                ))

        self.assertEqual(raised.exception.status_code, 403)
        create.assert_not_called()


class YearlyReportContractTests(unittest.TestCase):
    def test_public_tahun_query_is_mapped_to_service_year_parameter(self):
        def get_yearly_summary(*, year):
            return {"year": year, "months": []}

        with patch.object(yearly_route, "require_admin"), patch.object(
            yearly_route.BulananService,
            "get_yearly_summary",
            side_effect=get_yearly_summary,
        ) as summary_mock:
            response = asyncio.run(
                yearly_route.laporan_tahunan(request=object(), tahun=2026)
            )

        self.assertEqual(response.status_code, 200)
        summary_mock.assert_called_once_with(year=2026)
        body = json.loads(response.body)
        self.assertTrue(body["success"])
        self.assertEqual(body["tahun"], 2026)


class ReportTemplateMacroTests(unittest.TestCase):
    def test_report_partials_resolve_macros_from_template_root(self):
        template_root = Path(__file__).resolve().parents[1] / "templates"
        env = Environment(loader=FileSystemLoader(str(template_root)))
        cases = {
            "portal_joki/admin/laporan/_header.html": (
                {
                    "url_for": lambda *args, **kwargs: "/export",
                    "tahun": 2026,
                    "bulan": 12,
                    "now": None,
                },
                "Laporan & Analitik",
            ),
            "portal_joki/admin/laporan/_summary.html": (
                {"statistik": {}},
                "Total Penugasan",
            ),
        }

        for template_name, (context, expected_text) in cases.items():
            with self.subTest(template=template_name):
                try:
                    markup = env.get_template(template_name).render(**context)
                except TemplateNotFound as exc:
                    self.fail(f"Template macro tidak ditemukan: {exc}")
                self.assertIn(expected_text, markup)

    def test_report_page_renders_empty_and_populated_states(self):
        template_root = Path(__file__).resolve().parents[1] / "templates"
        env = Environment(
            loader=FileSystemLoader(str(template_root)),
            undefined=ChainableUndefined,
            autoescape=True,
        )
        request = SimpleNamespace(
            url=SimpleNamespace(path="/admin/portal-joki/laporan"),
            state=SimpleNamespace(user={"_csrf_token": "test"}),
            scope={"state": {"user": {"_csrf_token": "test"}}},
        )

        for rows, expected, missing in (
            ([], "Belum ada data pada periode ini.", "Joki Uji"),
            (
                [
                    {
                        "tanggal": "2026-12-06",
                        "joki_nama": "Joki Uji",
                        "kloter_nama": "Kloter Uji",
                        "target_judul": 100,
                        "status": 0,
                    }
                ],
                "Joki Uji",
                "Belum ada data pada periode ini.",
            ),
        ):
            with self.subTest(populated=bool(rows)):
                markup = env.get_template(
                    "portal_joki/admin/laporan/index.html"
                ).render(
                    request=request,
                    user={},
                    admin={},
                    url_for=lambda *args, **kwargs: "/",
                    title="Laporan",
                    tahun=2026,
                    bulan=12,
                    month_name="Desember",
                    view="bulanan",
                    now=None,
                    statistik={},
                    bulanan=rows,
                    harian=[],
                    joki_list=[],
                    get_status_color=lambda status: "secondary",
                    get_status_label=lambda status: "Pending",
                )

                self.assertIn("Laporan &amp; Analitik", markup)
                self.assertIn("Total Penugasan", markup)
                self.assertIn(expected, markup)
                self.assertNotIn(missing, markup)


if __name__ == "__main__":
    unittest.main()
