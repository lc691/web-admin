import json
import unittest
from html.parser import HTMLParser
from pathlib import Path
from types import SimpleNamespace

from app.core.templates import templates


ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = ROOT / "tests/fixtures/portal_joki_csrf_ajax_manifest.json"
PARTIAL_INCLUDE = '{% include "portal_joki/admin/_csrf_ajax.html" %}'


class _TokenElementParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.elements = []
        self.text = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get("id") == "portalJokiCsrfToken":
            self.elements.append((tag, attrs))

    def handle_data(self, data):
        self.text.append(data)


class AdminAjaxCsrfManifestTests(unittest.TestCase):
    EXPECTED_HEADER_PROTECTED_METHODS = {
        ("POST", "/admin/portal-joki/catatan/bulk-delete"),
        ("PUT", "/admin/portal-joki/joki/{joki_id}/update"),
        ("PATCH", "/admin/portal-joki/joki/{joki_id}/update"),
        ("POST", "/admin/portal-joki/holiday/create"),
        ("POST", "/admin/portal-joki/holiday/update"),
        ("POST", "/admin/portal-joki/holiday/delete"),
        ("POST", "/admin/portal-joki/holiday/bulk-delete"),
        ("POST", "/admin/portal-joki/penugasan/{penugasan_id}/status"),
        ("POST", "/admin/portal-joki/review/{review_id}/approve"),
        ("POST", "/admin/portal-joki/review/{review_id}/reject"),
        ("POST", "/admin/portal-joki/review/{review_id}/comment"),
    }

    def setUp(self):
        self.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    def test_manifest_classifies_every_header_protected_active_route(self):
        records = (
            self.manifest["requests"]
            + self.manifest["protected_without_current_in_repo_javascript_caller"]
        )
        actual = {(item["method"], item["path"]) for item in records}
        self.assertEqual(actual, self.EXPECTED_HEADER_PROTECTED_METHODS)
        for record in records:
            with self.subTest(path=record["path"], method=record["method"]):
                self.assertTrue(record["backend"])
                self.assertTrue(record["request_helper"])
                self.assertTrue(record["payload"])
                self.assertTrue(record["covered"])

    def test_each_active_javascript_mutation_caller_uses_shared_fetch_helper(self):
        callers = {item["caller"] for item in self.manifest["requests"]}
        self.assertEqual(len(callers), 4)
        for relative_path in callers:
            with self.subTest(caller=relative_path):
                source = (ROOT / relative_path).read_text(encoding="utf-8")
                self.assertIn("portalJokiAdminFetch(", source)
                self.assertNotIn("fetch(", source)

    def test_mutation_pages_include_the_session_token_helper(self):
        pages = (
            "templates/portal_joki/admin/catatan/index.html",
            "templates/portal_joki/admin/master_joki/index.html",
            "templates/portal_joki/admin/holiday/index.html",
            "templates/portal_joki/admin/review/index.html",
            "templates/portal_joki/admin/review/detail.html",
            "templates/portal_joki/admin/penugasan/detail/index.html",
        )
        for relative_path in pages:
            with self.subTest(page=relative_path):
                source = (ROOT / relative_path).read_text(encoding="utf-8")
                self.assertIn(PARTIAL_INCLUDE, source)
                template_name = relative_path.removeprefix("templates/")
                templates.env.get_template(template_name)

    def test_shared_ajax_token_element_uses_escaped_active_session_claim(self):
        token = 'ajax<&"csrf-token'
        request = SimpleNamespace(
            state=SimpleNamespace(user={"_csrf_token": token})
        )
        rendered = templates.env.get_template(
            "portal_joki/admin/_csrf_ajax.html"
        ).render(request=request)
        parser = _TokenElementParser()
        parser.feed(rendered)
        self.assertEqual(len(parser.elements), 1)
        tag, attrs = parser.elements[0]
        self.assertEqual(tag, "div")
        self.assertEqual(attrs.get("data-token"), token)
        self.assertIn("&lt;", rendered)
        self.assertIn("&amp;", rendered)
        self.assertNotIn(token, "".join(parser.text))


if __name__ == "__main__":
    unittest.main()
