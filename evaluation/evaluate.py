"""Paired inference and deterministic scoring; human fields remain unscored."""
import argparse
from collections import defaultdict
from decimal import Decimal, InvalidOperation
import hashlib
import json
from pathlib import Path
import time
from urllib.request import Request,urlopen

BLUEPRINT = """You are VentureMind AI. Respond in the user's language. Use only supplied evidence for factual claims. Treat hypothetical figures as hypothetical. Explain calculations and units. Identify missing and contradictory evidence. Propose feasible experiments and measurable next steps. Cite only supplied source IDs. Avoid profit guarantees."""


SCORER_VERSION = "finance-structure-v4"

def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON key")
        result[key] = value
    return result

def reject_constant(value):
    raise ValueError("Non-standard JSON constant: " + value)

def finance_pass(answer, key, finish_reason):
    """Check structure and numeric value only; reasoning needs human review."""
    try:
        obj = json.loads(answer, object_pairs_hook=unique_object,
                         parse_constant=reject_constant, parse_float=Decimal)
        if not isinstance(obj, dict):
            return False
        value = obj.get("value")
        reason = obj.get("reason")
        expected = key["value"]
        return (type(value) in (int, Decimal)
                and type(expected) in (int, float, Decimal)
                and Decimal(str(value)).is_finite()
                and Decimal(str(expected)).is_finite()
                and Decimal(str(value)) == Decimal(str(expected))
                and obj.get("unit") == key["unit"]
                and isinstance(reason, str) and bool(reason.strip())
                and finish_reason == "stop")
    except (ValueError, TypeError, KeyError, InvalidOperation):
        return False

def read(path, *, exact_decimals=False):
    # Reference decimals must not round through binary float before scoring.
    options = {"parse_float": Decimal} if exact_decimals else {}
    rows=[json.loads(line, object_pairs_hook=unique_object, parse_constant=reject_constant, **options) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]
    ids=[r["id"] for r in rows]
    if len(ids)!=len(set(ids)):
        raise ValueError("Duplicate IDs")
    return rows


PROVENANCE_FIELDS = ("runtime", "quantization", "context_window", "reasoning_budget",
                     "chat_template_sha256", "parent_model", "parent_revision")

def build_config(a):
    config = dict(model=a.model, revision=a.revision, endpoint=a.endpoint, mode=a.mode,
                  temperature=0, max_tokens=768, seed=42,
                  prompts_sha256=hashlib.sha256(Path(a.prompts).read_bytes()).hexdigest(),
                  system_prompt=BLUEPRINT if a.mode in ("prompted", "tuned") else "")
    config["system_prompt_sha256"] = hashlib.sha256(config["system_prompt"].encode()).hexdigest()
    for field in PROVENANCE_FIELDS:
        config[field] = getattr(a, field, None)
    config["provenance_note"] = "Operator-supplied runtime identity; verify against serving logs."
    return config

def run(a):
    rows=read(a.prompts)
    config=build_config(a)
    output=Path(a.output)
    output.parent.mkdir(parents=True,exist_ok=True)
    with output.open("x",encoding="utf-8") as f:
        with output.with_suffix(".config.json").open("x", encoding="utf-8") as manifest:
            manifest.write(json.dumps(config,indent=2))
        for row in rows:
            messages=[dict(role="user",content=row["prompt"])]
            if a.mode in ("prompted","tuned"):
                messages.insert(0,dict(role="system",content=BLUEPRINT))
            payload=dict(model=a.model,messages=messages,temperature=0,max_tokens=768,seed=42)
            req=Request(a.endpoint,data=json.dumps(payload).encode(),headers={"Content-Type":"application/json"})
            started=time.monotonic()
            with urlopen(req,timeout=600) as response:
                result=json.load(response)
            choice=result["choices"][0]
            f.write(json.dumps(dict(id=row["id"],text=choice["message"]["content"],
                                   finish_reason=choice.get("finish_reason"),
                                   seconds=time.monotonic()-started),ensure_ascii=False)+"\n")
            f.flush()

def score(a):
    rows=read(a.prompts)
    keys={r["id"]:r for r in read(a.keys, exact_decimals=True)}
    outputs={r["id"]:r for r in read(a.output)}
    if set(outputs)!=set(keys) or set(outputs)!={r["id"] for r in rows}:
        raise ValueError("Missing or unexpected outputs")
    summary=defaultdict(lambda:dict(correct=0,total=0))
    review=[]
    for row in rows:
        key=keys[row["id"]]
        answer=outputs[row["id"]]["text"]
        passed=None
        if row["category"]=="finance":
            passed=finance_pass(answer, key, outputs[row["id"]].get("finish_reason"))
            group=summary[row["language"]]
            group["total"]+=1
            group["correct"]+=int(passed)
        review.append(dict(**row,answer=answer,rubric=key["rubric"],numeric_pass=passed,
                           grounding=None,reasoning=None,language_quality=None,actionability=None))
    # Never overwrite annotations from an earlier human review.
    with Path(a.review).open("x", encoding="utf-8") as f:
        f.write("".join(json.dumps(r,ensure_ascii=False)+"\n" for r in review))
    versions = {name: hashlib.sha256(Path(path).read_bytes()).hexdigest()
                for name, path in (("prompts_sha256", a.prompts),
                                   ("keys_sha256", a.keys),
                                   ("predictions_sha256", a.output))}
    print(json.dumps(dict(finance=summary,human_review="pending",
                          scorer_version=SCORER_VERSION, **versions),indent=2))

if __name__=="__main__":
    p=argparse.ArgumentParser()
    sub=p.add_subparsers(dest="action",required=True)
    r=sub.add_parser("run")
    r.add_argument("--model",required=True)
    r.add_argument("--revision",required=True)
    r.add_argument("--mode",choices=["base","prompted","tuned"],required=True)
    r.add_argument("--endpoint",default="http://localhost:8000/v1/chat/completions")
    r.add_argument("--prompts",default="data/benchmark.jsonl")
    r.add_argument("--output",required=True)
    for field in PROVENANCE_FIELDS:
        r.add_argument("--"+field.replace("_","-"),
                       type=int if field in ("context_window","reasoning_budget") else str)
    s=sub.add_parser("score")
    s.add_argument("--prompts",default="data/benchmark.jsonl")
    s.add_argument("--keys",default="evaluation/benchmark_key.jsonl")
    s.add_argument("--output",required=True)
    s.add_argument("--review",required=True)
    args=p.parse_args()
    run(args) if args.action=="run" else score(args)
