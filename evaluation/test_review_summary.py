"""Synthetic fixtures only; these are not human evaluations."""
import unittest
from review_summary import summarize

def row(uid="a", **kwargs):
    return dict(id=uid,language="en",category="finance",numeric_pass=True,**kwargs)

class ReviewCoverage(unittest.TestCase):
    def test_unreviewed_is_pending(self):
        report=summarize([row()])
        group=report["groups"][0]
        self.assertEqual(report["fully_reviewed"],0)
        self.assertEqual(group["dimensions"]["reasoning"],dict(passed=0,reviewed=0,pending=1))
        self.assertEqual(group["finance"]["pending_explanation"],1)

    def test_numeric_pass_with_wrong_reason_is_not_joint_pass(self):
        report=summarize([row(reasoning=False,reviewer_id="fixture-reviewer",reviewed_at="2026-12-04")])
        finance=report["groups"][0]["finance"]
        self.assertEqual(finance["explanation_reviewed"],1)
        self.assertEqual(finance["numeric_and_reasoning_pass"],0)

    def test_full_review_and_language_breakdown(self):
        reviewed=dict(grounding=True,reasoning=True,language_quality=False,actionability=True,
                      reviewer_id="fixture-reviewer",reviewed_at="2026-12-04")
        tamil=row("b")
        tamil["language"]="ta"
        report=summarize([row(**reviewed),tamil])
        self.assertEqual(report["total"],2)
        self.assertEqual(report["fully_reviewed"],1)
        self.assertEqual(report["groups"][0]["finance"]["numeric_and_reasoning_pass"],1)
        self.assertEqual(report["groups"][1]["dimensions"]["reasoning"]["pending"],1)

    def test_invalid_or_unattributed_judgments_rejected(self):
        for values in (dict(reasoning=True),dict(reasoning="pass"),
                       dict(reasoning=1),dict(reasoning=True,reviewer_id="x")):
            with self.subTest(values=values), self.assertRaises(ValueError):
                summarize([row(**values)])

    def test_duplicates_rejected(self):
        with self.assertRaises(ValueError):
            summarize([row(),row()])

if __name__ == "__main__":
    unittest.main()
