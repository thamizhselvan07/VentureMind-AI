import unittest
from app import checked_answer


def response(text, finish="stop"):
    return {"choices": [{"finish_reason": finish, "message": {"content": text}}]}


class EvidenceBoundaryTests(unittest.TestCase):
    def test_supplied_url_markdown(self):
        text = "Read [source](https://example.org/report)."
        self.assertEqual(checked_answer(response(text), "Source: https://example.org/report"), text)

    def test_invented_path_rejected(self):
        with self.assertRaises(ValueError):
            checked_answer(response("https://example.org/invented"), "https://example.org/report")

    def test_invented_domain_rejected(self):
        with self.assertRaises(ValueError):
            checked_answer(response("https://example.org.evil.test/report"), "https://example.org/report")

    def test_no_evidence_no_url(self):
        text = "Revenue is unknown; estimate costs before choosing a price."
        self.assertEqual(checked_answer(response(text), ""), text)
        with self.assertRaises(ValueError):
            checked_answer(response("Source: https://example.org/report"), "")

    def test_truncated_and_unknown_finish_rejected(self):
        for reason in ("length", "content_filter", None):
            with self.subTest(reason=reason), self.assertRaises(ValueError):
                checked_answer(response("A partial plan", reason), "")

    def test_blank_report_rejected(self):
        for text in ("", "  ", None):
            with self.subTest(text=text), self.assertRaises(ValueError):
                checked_answer(response(text), "")


if __name__ == "__main__":
    unittest.main()
