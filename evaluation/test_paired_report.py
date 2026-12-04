"""Synthetic outcomes only; no measured model scores."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from paired_report import paired, compare
from test_comparison import configs

class PairedReports(unittest.TestCase):
    def test_improvements_regressions_and_denominators(self):
        rows=[dict(id=str(i),family="f"+str(i//2)) for i in range(4)]
        left=dict(zip("0123",(True,False,False,True)))
        right=dict(zip("0123",(False,True,True,True)))
        report=paired(rows,left,right)
        self.assertEqual(report["left_pass"],2)
        self.assertEqual(report["right_pass"],3)
        self.assertEqual(report["delta"],.25)
        self.assertEqual(report["regressed_ids"],["0"])
        self.assertEqual(report["improved_ids"],["1","2"])
        self.assertEqual(report["families"],2)
        self.assertEqual(report,paired(rows,left,right))

    def test_one_family_has_no_interval(self):
        report=paired([dict(id="x",family="one")],{"x":False},{"x":True})
        self.assertIsNone(report["interval_95"])

    def test_identical_models_have_zero_difference(self):
        rows=[dict(id=str(i),family=str(i)) for i in range(3)]
        values={"0":True,"1":False,"2":True}
        self.assertEqual(paired(rows,values,values)["interval_95"],[0,0])

    def test_missing_family_rejected(self):
        with self.assertRaises(ValueError):
            paired([dict(id="x")],{"x":False},{"x":True})

    def test_complete_comparison_and_missing_outputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            rows=[dict(id=str(i),family=str(i//2),language="en" if i%2==0 else "ta",
                       category="finance",prompt="synthetic fixture") for i in range(4)]
            keys=[dict(id=r["id"],value=12,unit="INR") for r in rows]
            for name,data in (("prompts",rows),("keys",keys)):
                (root/name).write_text("".join(json.dumps(r)+"\n" for r in data))
            manifests=configs()
            paths={}
            for mode in manifests:
                path=root/(mode+".jsonl")
                paths[mode]=str(path)
                predictions=[dict(id=r["id"],text=json.dumps(dict(value=12,unit="INR",reason="fixture")),finish_reason="stop") for r in rows]
                path.write_text("".join(json.dumps(r)+"\n" for r in predictions))
                manifests[mode]["prompts_sha256"]=hashlib.sha256((root/"prompts").read_bytes()).hexdigest()
                path.with_suffix(".config.json").write_text(json.dumps(manifests[mode]))
            report=compare(root/"prompts",root/"keys",paths)
            self.assertEqual(report["finance_prompt_count"],4)
            self.assertEqual(report["results"]["language:ta"]["base_vs_tuned"]["total"],2)
            Path(paths["tuned"]).write_text("")
            with self.assertRaises(ValueError):
                compare(root/"prompts",root/"keys",paths)

if __name__=="__main__":
    unittest.main()
