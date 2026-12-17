import unittest
from pathlib import Path


class RefactorMarkupRegressionTests(unittest.TestCase):
    def test_holiday_page_has_no_literal_markdown_fence(self):
        template = (
            Path(__file__).resolve().parents[1]
            / "templates/portal_joki/admin/holiday/index.html"
        )
        source = template.read_text()

        self.assertNotRegex(source, r"(?m)^```\s*$")
        self.assertIn('id="holidayConfig"', source)


if __name__ == "__main__":
    unittest.main()
