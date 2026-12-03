"""Run from the extracted directory. Requires Python 3.9+."""
import argparse
from collections import Counter
import json
from pathlib import Path
from urllib.request import Request, urlopen

def read(path):
    rows = [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]
    result = {row["id"]: row for row in rows}
    if len(rows) != len(result):
        raise ValueError(f"Duplicate IDs in {path}")
    return result

def score(predictions):
    dev, keys, outputs = read("data/validation.jsonl"), read("evaluation/validation_key.jsonl"), read(predictions)
    if not dev or dev.keys() != keys.keys() or keys.keys() != outputs.keys():
        raise ValueError("Expected one output for every development prompt")
    totals, hits = Counter(), Counter()
    for uid, row in dev.items():
        try:
            response = json.loads(outputs[uid]["text"])
            if not isinstance(response, dict):
                raise ValueError()
            value = response["value"]
            gold = keys[uid]["value"]
            correct = (value is None if gold is None else type(value) in (int, float) and value == gold)
            reason_present = isinstance(response.get("reason"), str) and bool(response["reason"].strip())
        except (KeyError, TypeError, ValueError):
            correct, reason_present = False, False
        passed = correct and reason_present
        print(uid, "PASS" if passed else "FAIL")
        totals[row["lang"]] += 1
        hits[row["lang"]] += int(passed)
    for lang in sorted(totals):
        print(lang, f"{hits[lang]}/{totals[lang]}")

def run(args):
    with Path(args.output).open("x", encoding="utf-8") as out:
        for uid, row in read("data/validation.jsonl").items():
            payload = dict(model=args.model, messages=[dict(role="user", content=row["prompt"])],
                           temperature=0, max_tokens=384)
            req = Request(args.endpoint, data=json.dumps(payload).encode(), headers={"Content-Type":"application/json"})
            with urlopen(req, timeout=240) as reply:
                text = json.load(reply)["choices"][0]["message"]["content"]
            out.write(json.dumps(dict(id=uid, text=text), ensure_ascii=False) + "\n")
            out.flush()

if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    sub = cli.add_subparsers(dest="command", required=True)
    s = sub.add_parser("score")
    s.add_argument("predictions")
    r = sub.add_parser("run")
    r.add_argument("output")
    r.add_argument("--model", default="Qwen/Qwen3.5-4B")
    r.add_argument("--endpoint", default="http://localhost:8000/v1/chat/completions")
    args = cli.parse_args()
    if args.command == "run":
        run(args)
    else:
        score(args.predictions)
