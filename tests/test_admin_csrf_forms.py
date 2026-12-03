import unittest
from html.parser import HTMLParser
from pathlib import Path
import re
from types import SimpleNamespace

from app.core.templates import templates


ROOT = Path(__file__).resolve().parents[1]


class _HiddenInputParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.inputs = []
        self.text = []

    def handle_starttag(self, tag, attrs):
        if tag == "input":
            self.inputs.append(dict(attrs))

    def handle_data(self, data):
        self.text.append(data)


class AdminCsrfFormTemplateTests(unittest.TestCase):
    FORM_INCLUDE_COUNTS = {
        "templates/portal_joki/admin/catatan/_toolbar.html": 1,
        "templates/portal_joki/admin/catatan/_table.html": 1,
        "templates/portal_joki/admin/catatan/form.html": 1,
        "templates/portal_joki/admin/master_kloter/form.html": 1,
        "templates/portal_joki/admin/master_kloter/partials/_table.html": 3,
        "templates/portal_joki/admin/master_kloter/partials/_toolbar.html": 1,
        "templates/portal_joki/admin/master_joki/_modal_create.html": 1,
        "templates/portal_joki/admin/master_joki/_modal_edit.html": 1,
        "templates/portal_joki/admin/master_joki/_modal_deactivate.html": 1,
        "templates/portal_joki/admin/master_joki/_modal_reset_password.html": 1,
        "templates/portal_joki/admin/master_joki/_table.html": 1,
        "templates/portal_joki/admin/penugasan/form/index.html": 1,
        "templates/portal_joki/admin/penugasan/detail/index.html": 1,
    }
    PARTIAL = '{% include "portal_joki/admin/_csrf_field.html" %}'

    def test_every_native_admin_mutation_form_includes_the_shared_field(self):
        for relative_path, expected_count in self.FORM_INCLUDE_COUNTS.items():
            with self.subTest(template=relative_path):
                source = (ROOT / relative_path).read_text(encoding="utf-8")
                self.assertEqual(source.count(self.PARTIAL), expected_count)
                template_name = relative_path.removeprefix("templates/")
                templates.env.get_template(template_name)
                for match in re.finditer(re.escape(self.PARTIAL), source):
                    form_start = source.rfind("<form", 0, match.start())
                    form_end = source.find("</form>", match.end())
                    self.assertGreaterEqual(form_start, 0)
                    self.assertGreater(form_end, match.end())
                    opening_tag = source[form_start : source.find(">", form_start) + 1]
                    self.assertRegex(opening_tag, re.compile(r"\bmethod\s*=\s*['\"]?post", re.I))

    def test_ajax_status_form_is_deliberately_not_integrated_in_this_phase(self):
        source = (
            ROOT / "templates/portal_joki/admin/penugasan/detail/index.html"
        ).read_text(encoding="utf-8")
        ajax_form_start = source.index('<form id="penugasanStatusForm"')
        ajax_form_end = source.index("</form>", ajax_form_start)
        self.assertNotIn(self.PARTIAL, source[ajax_form_start:ajax_form_end])

    def test_shared_field_renders_escaped_token_only_as_hidden_value(self):
        token = 'csrf<&"token'
        request = SimpleNamespace(
            state=SimpleNamespace(user={"_csrf_token": token})
        )
        rendered = templates.env.get_template(
            "portal_joki/admin/_csrf_field.html"
        ).render(request=request)
        parser = _HiddenInputParser()
        parser.feed(rendered)

        csrf_inputs = [
            attrs
            for attrs in parser.inputs
            if attrs.get("name") == "csrf_token"
        ]
        self.assertEqual(len(csrf_inputs), 1)
        self.assertEqual(csrf_inputs[0].get("type"), "hidden")
        self.assertEqual(csrf_inputs[0].get("value"), token)
        self.assertNotIn(token, "".join(parser.text))
        self.assertNotIn(token, csrf_inputs[0].get("action", ""))
        self.assertIn("&lt;", rendered)
        self.assertIn("&amp;", rendered)


if __name__ == "__main__":
    unittest.main()
