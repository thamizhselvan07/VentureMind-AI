import json
import unittest
from citation_checks import check_citations


class CitationIDs(unittest.TestCase):
    def check(self, ids, **kwargs):
        return check_citations(json.dumps({"citations": ids}), ["S1", "SRC-2"],
                               finish_reason="stop", **kwargs)

    def test_known_ids_are_not_entailment(self):
        result = self.check(["S1", "SRC-2"])
        self.assertTrue(result["passed"])
        self.assertEqual((result["valid_unique_ids"], result["total_unique_ids"]), (2, 2))
        self.assertEqual(result["entailment"], "unmeasured")

    def test_unknown_case_sensitive_id(self):
        result = self.check(["S1", "s1"])
        self.assertFalse(result["passed"])
        self.assertEqual(result["unknown_ids"], ["s1"])
        self.assertEqual(result["valid_unique_ids"], 1)

    def test_required_and_optional_empty(self):
        self.assertFalse(self.check([])["passed"])
        result = self.check([], citation_required=False)
        self.assertIsNone(result["passed"])
        self.assertEqual(result["status"], "not_applicable")
        self.assertEqual(result["total_unique_ids"], 0)

    def test_duplicate_ids_do_not_inflate_denominator(self):
        result = self.check(["S1", "S1"])
        self.assertFalse(result["passed"])
        self.assertEqual(result["total_unique_ids"], 1)

    def test_malformed_ids_or_array(self):
        for ids in ("S1", None, [1], [True], [""], [" S1"], ["S1, SRC-2"], [["S1"]]):
            with self.subTest(ids=ids):
                self.assertFalse(self.check(ids)["passed"])

    def test_missing_invalid_or_duplicate_json(self):
        for answer in ('{}', '[]', 'not json', '{"citations":["S1"],"citations":[]}',
                       '{"citations":["S1"],"value":NaN}', None):
            with self.subTest(answer=answer):
                self.assertFalse(check_citations(answer, ["S1"], finish_reason="stop")["passed"])

    def test_incomplete_never_passes_even_with_valid_id(self):
        for reason in (None, "length", "content_filter", "tool_calls"):
            with self.subTest(reason=reason):
                self.assertFalse(check_citations('{"citations":["S1"]}', ["S1"],
                                                  finish_reason=reason)["passed"])

    def test_invalid_manifest_is_configuration_error(self):
        for ids in ("S1", ["S1", "S1"], [""], [True]):
            with self.subTest(ids=ids), self.assertRaises(ValueError):
                check_citations('{"citations":[]}', ids)

    def test_no_sources_cannot_validate_invented_source(self):
        result = check_citations('{"citations":["S1"]}', [], finish_reason="stop")
        self.assertEqual(result["unknown_ids"], ["S1"])
        self.assertFalse(result["passed"])


if __name__ == "__main__":
    unittest.main()
