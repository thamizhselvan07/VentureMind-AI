"""Validate the public data contract and guard deterministic finance scoring."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

root=Path(__file__).resolve().parents[1]
def read(name):
    return [json.loads(x) for x in (root/name).read_text(encoding="utf-8").splitlines()]
def main():
    train=read("data/train.jsonl")
    bench=read("data/benchmark.jsonl")
    keys=read("evaluation/benchmark_key.jsonl")
    for rows in [train,bench,keys]:
        assert len(rows)==len({r["id"] for r in rows})
    assert {r["id"] for r in bench}=={r["id"] for r in keys}
    assert not ({r["prompt"] for r in train} & {r["prompt"] for r in bench})
    assert len(bench)==200
    assert len({r["family"] for r in bench})==20
    for line in (root/"evaluation/frozen.sha256").read_text().splitlines():
        sha,name=line.split()
        assert hashlib.sha256((root/name).read_bytes()).hexdigest()==sha
    lookup={r["id"]:r for r in keys}
    with tempfile.TemporaryDirectory() as tmp:
        prediction=Path(tmp)/"predictions.jsonl"
        for valid,expected in [(True,40),(False,0)]:
            review=Path(tmp)/f"review-{valid}.jsonl"
            rows=[dict(id=r["id"],text=json.dumps(dict(value=lookup[r["id"]]["value"] if valid else True,
                  unit=lookup[r["id"]]["unit"],reason="fixture")),finish_reason="stop") for r in bench]
            prediction.write_text("".join(json.dumps(r)+"\n" for r in rows))
            result=subprocess.check_output(["python","evaluation/evaluate.py","score","--output",str(prediction),"--review",str(review)],cwd=root,text=True)
            score=json.loads(result)
            assert sum(g["correct"] for g in score["finance"].values())==expected
    print("Data contracts, frozen hashes and financial scoring checks passed.")
    print(dict(Counter(r["language"] for r in train)))
if __name__=="__main__":
    main()
