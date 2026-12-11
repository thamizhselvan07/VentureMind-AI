"""Offline scorer fixtures; none are model predictions or training examples."""
import contextlib
import hashlib
import io
import json
from pathlib import Path
from types import SimpleNamespace
import tempfile
import unittest
import evaluate

class FinanceScoring(unittest.TestCase):
    def test_valid_structure(self):
        for value in (12, 12.0):
            with self.subTest(value=value):
                self.assertTrue(evaluate.finance_pass(
                    json.dumps(dict(value=value,unit="INR",reason="A calculation.")),
                    dict(value=12,unit="INR"),"stop"))

    def test_invalid_answers(self):
        valid = dict(value=12,unit="INR",reason="Calculation")
        cases = [
            json.dumps(dict(valid, reason=reason))
            for reason in (None, 1, True, {}, ["text"], "", "  ")
        ] + [
            json.dumps(dict(valid, value=True)),
            json.dumps(dict(valid, value=13)),
            json.dumps(dict(valid, unit="USD")),
            "[]", "null", "not json",
            '{"value":99,"value":12,"unit":"INR","reason":"text"}',
            '{"value":12,"unit":"INR","reason":"text","extra":NaN}',
            '{"value":1e999,"unit":"INR","reason":"text"}',
        ]
        for answer in cases:
            with self.subTest(answer=answer):
                self.assertFalse(evaluate.finance_pass(answer, dict(value=12,unit="INR"),"stop"))
        self.assertFalse(evaluate.finance_pass(json.dumps(valid),dict(value=12,unit="INR"),"length"))

    def test_exact_decimal_values_and_completion_status(self):
        key = dict(value=12, unit="INR")
        for numeric in ("12.0000000000000001", "11.9999999999999999"):
            answer = '{"value":' + numeric + ',"unit":"INR","reason":"fixture"}'
            self.assertFalse(evaluate.finance_pass(answer, key, "stop"))
        valid = '{"value":1.2e1,"unit":"INR","reason":"fixture"}'
        self.assertTrue(evaluate.finance_pass(valid, key, "stop"))
        for finish in (None, "length", "content_filter", "tool_calls", "unknown"):
            with self.subTest(finish=finish):
                self.assertFalse(evaluate.finance_pass(valid, key, finish))
        decimal = '{"value":0.1,"unit":"INR","reason":"fixture"}'
        self.assertTrue(evaluate.finance_pass(decimal, dict(value=0.1,unit="INR"), "stop"))

    def test_reference_precision_survives_jsonl_loading(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root/"prompts").write_text(
                '{"id":"precision","language":"en","category":"finance","prompt":"fixture"}\n')
            (root/"keys").write_text(
                '{"id":"precision","value":12.0000000000000001,"unit":"INR","rubric":"fixture"}\n')
            args = SimpleNamespace(**{n: str(root/n) for n in ("prompts", "keys", "output", "review")})
            for numeric, expected in (("12", 0), ("12.0000000000000001", 1)):
                with self.subTest(numeric=numeric):
                    answer = '{"value":' + numeric + ',"unit":"INR","reason":"fixture"}'
                    (root/"output").write_text(json.dumps(dict(
                        id="precision", text=answer, finish_reason="stop")) + "\n")
                    captured = io.StringIO()
                    with contextlib.redirect_stdout(captured):
                        evaluate.score(args)
                    report = json.loads(captured.getvalue())
                    self.assertEqual(report["finance"]["en"], dict(correct=expected, total=1))
                    (root/"review").unlink()

    def test_jsonl_rejects_ambiguous_fields_and_constants(self):
        cases = [
            '{"id":"first","id":"second"}',
            '{"id":"x","value":99,"value":12}',
            '{"id":"x","metadata":{"source":"a","source":"b"}}',
            '{"id":"x","value":NaN}',
            '{"id":"x","value":Infinity}',
            '{"id":"x","value":-Infinity}',
        ]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"records.jsonl"
            for exact in (False, True):
                for record in cases:
                    with self.subTest(exact=exact, record=record):
                        path.write_text(record + "\n")
                        with self.assertRaises(ValueError):
                            evaluate.read(path, exact_decimals=exact)
            path.write_text('{"id":"x","text":"தமிழ்"}\n')
            self.assertEqual(evaluate.read(path)[0]["text"], "தமிழ்")

    def test_report_versions_denominators_and_review_preservation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            rows=[dict(id="en",language="en",category="finance",prompt="fixture"),
                  dict(id="ta",language="ta",category="finance",prompt="fixture")]
            keys=[dict(id=r["id"],value=12,unit="INR",rubric="fixture") for r in rows]
            outputs=[dict(id=r["id"],text=json.dumps(dict(value=12,unit="INR",
                       reason="valid" if r["id"]=="en" else ["invalid"])),finish_reason="stop") for r in rows]
            for name, data in (("prompts",rows),("keys",keys),("output",outputs)):
                (root/name).write_text("".join(json.dumps(r)+"\n" for r in data))
            args=SimpleNamespace(**{n:str(root/n) for n in ("prompts","keys","output","review")})
            captured=io.StringIO()
            with contextlib.redirect_stdout(captured):
                evaluate.score(args)
            report=json.loads(captured.getvalue())
            self.assertEqual(report["finance"],{"en":{"correct":1,"total":1},"ta":{"correct":0,"total":1}})
            self.assertEqual(report["scorer_version"],"finance-structure-v4")
            for field,path in (("prompts_sha256","prompts"),("keys_sha256","keys"),("predictions_sha256","output")):
                self.assertEqual(report[field],hashlib.sha256((root/path).read_bytes()).hexdigest())
            reviews=[json.loads(line) for line in (root/"review").read_text().splitlines()]
            self.assertTrue(all(row["reasoning"] is None for row in reviews))
            (root/"review").write_text("Existing human annotations")
            with self.assertRaises(FileExistsError):
                evaluate.score(args)
            self.assertEqual((root/"review").read_text(),"Existing human annotations")

if __name__ == "__main__":
    unittest.main()
