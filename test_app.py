import io
import json
import unittest
from unittest.mock import patch

from app import checked_answer, compose_evidence, load_catalog
from dashboard.reporting import dashboard_data, gradio_report, parse_brief


class SpaceReportTests(unittest.TestCase):
    endpoint = "https://example.org/gradio_api/call/v2/generate_report"

    @patch("dashboard.reporting.urlopen")
    def test_tamil_report_uses_named_inputs_and_reads_the_completed_job(self, request):
        request.side_effect = [
            io.BytesIO(b'{"event_id":"abc123"}'),
            io.BytesIO('event: heartbeat\ndata: null\n\nevent: complete\ndata: ["ஏழு கடைகள்"]\n\n'.encode()),
        ]
        answer = gradio_report(self.endpoint, "எத்தனை கடைகள்?", "ta", "சோதனை")
        self.assertEqual(answer, "ஏழு கடைகள்")
        submission = request.call_args_list[0].args[0]
        self.assertEqual(submission.full_url, self.endpoint)
        self.assertEqual(json.loads(submission.data), {
            "question": "எத்தனை கடைகள்?", "language": "தமிழ்", "evidence": "சோதனை",
        })
        self.assertEqual(request.call_args.args[0], "https://example.org/gradio_api/call/generate_report/abc123")

    @patch("dashboard.reporting.urlopen")
    def test_report_cannot_introduce_an_unsupplied_url(self, request):
        request.side_effect = [
            io.BytesIO(b'{"event_id":"a1"}'),
            io.BytesIO(b'event: complete\ndata: ["See https://example.org/unknown"]\n\n'),
        ]
        with self.assertRaisesRegex(ValueError, "links absent"):
            gradio_report(self.endpoint, "Check the claim", "en", "https://example.org/source")

    def test_space_limits_apply_to_composed_evidence(self):
        limits = dashboard_data(self.endpoint, "VentureMind V11", [])
        payload = {"question": "Q" * limits["question_limit"], "evidence": "A" * limits["evidence_limit"]}
        catalog = load_catalog()
        self.assertEqual(parse_brief(payload, catalog, self.endpoint, compose_evidence)[2], payload["evidence"])
        payload["sources"] = [catalog[0]["id"]]
        with self.assertRaisesRegex(ValueError, "fewer saved references"):
            parse_brief(payload, catalog, self.endpoint, compose_evidence)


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


class CatalogEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.catalog = [dict(id="S1", title="Historical source", publisher="Fixture",
                             url="https://example.org/source", accessed="2020-01-01",
                             published=None, evidence="A historical definition.",
                             limitation="Does not measure demand.", terms="Attribute fixture.",
                             use="reference only", extra_provenance={"revision": "v1"})]

    def test_no_implicit_selection(self):
        self.assertEqual(compose_evidence("user evidence", [], self.catalog), "user evidence")
        self.assertEqual(compose_evidence("", [], self.catalog), "")

    def test_selected_records_preserve_all_metadata(self):
        payload = json.loads(compose_evidence("Tamil தமிழ்", ["S1"], self.catalog))
        self.assertEqual(payload["selected_catalog_records"], self.catalog)
        self.assertEqual(payload["manual_evidence"], "Tamil தமிழ்")
        self.assertIn("no live search", payload["catalog_status"])
        self.assertIn("Reference-only", payload["catalog_status"])

    def test_unknown_or_duplicate_selection_rejected(self):
        for selection in (["FTSRC-UNSELECTED"], ["S1", "S1"]):
            with self.subTest(selection=selection), self.assertRaises(ValueError):
                compose_evidence("", selection, self.catalog)

    def test_only_selected_urls_are_allowed(self):
        combined = compose_evidence("", ["S1"], self.catalog)
        answer = "See https://example.org/source"
        self.assertEqual(checked_answer(response(answer), combined), answer)
        with self.assertRaises(ValueError):
            checked_answer(response(answer), compose_evidence("", [], self.catalog))

    def test_app_catalog_has_provenance_and_no_final_sources(self):
        records = load_catalog()
        self.assertTrue(records)
        self.assertTrue(all(not row["id"].startswith("FTSRC-") for row in records))
        self.assertTrue(all("terms" in row and "limitation" in row and "accessed" in row for row in records))


if __name__ == "__main__":
    unittest.main()
