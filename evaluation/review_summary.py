"""Summarize explicitly attributed human reviews; never infer human judgments."""
import argparse
import hashlib
import json
from pathlib import Path

FIELDS = ("grounding", "reasoning", "language_quality", "actionability")
VERSION = "human-review-v1"

def summarize(rows):
    ids = [row["id"] for row in rows]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate review IDs")
    groups = {}
    def blank():
        return dict(total=0, fully_reviewed=0, reviewer_ids=[],
                    dimensions={f: dict(passed=0, reviewed=0, pending=0) for f in FIELDS},
                    finance=dict(total=0, explanation_reviewed=0,
                                 numeric_and_reasoning_pass=0, pending_explanation=0))
    for row in rows:
        judgments = [row.get(f) for f in FIELDS]
        if any(value is not None and type(value) is not bool for value in judgments):
            raise ValueError(f"{row['id']}: judgments must be true, false or null")
        reviewer = row.get("reviewer_id")
        reviewed_at = row.get("reviewed_at")
        if any(value is not None for value in judgments):
            if not isinstance(reviewer, str) or not reviewer.strip():
                raise ValueError(f"{row['id']}: attributed reviewer required")
            if not isinstance(reviewed_at, str) or not reviewed_at.strip():
                raise ValueError(f"{row['id']}: review date required")
        numeric = row.get("numeric_pass")
        if numeric is not None and type(numeric) is not bool:
            raise ValueError(f"{row['id']}: numeric_pass must be boolean or null")
        language, category = row["language"], row["category"]
        group_key = (language, category)
        if group_key not in groups:
            groups[group_key] = blank()
        group = groups[group_key]
        group["total"] += 1
        group["fully_reviewed"] += int(all(value is not None for value in judgments))
        if any(value is not None for value in judgments) and reviewer not in group["reviewer_ids"]:
            group["reviewer_ids"].append(reviewer)
        for field in FIELDS:
            counts = group["dimensions"][field]
            value = row.get(field)
            counts["pending"] += int(value is None)
            counts["reviewed"] += int(value is not None)
            counts["passed"] += int(value is True)
        if category == "finance":
            finance = group["finance"]
            finance["total"] += 1
            reviewed = row.get("reasoning") is not None and numeric is not None
            finance["explanation_reviewed"] += int(reviewed)
            finance["pending_explanation"] += int(not reviewed)
            finance["numeric_and_reasoning_pass"] += int(
                reviewed and numeric is True and row["reasoning"] is True)
    return dict(version=VERSION, total=len(rows),
                fully_reviewed=sum(g["fully_reviewed"] for g in groups.values()),
                groups=[dict(language=lang,category=cat,**g)
                        for (lang,cat),g in sorted(groups.items())],
                limitation="Attributed judgments are supplied by reviewers, not verified identities. "
                           "Coverage is not model accuracy; pending judgments are not failures.")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("review")
    args = parser.parse_args()
    raw = Path(args.review).read_bytes()
    rows = [json.loads(line) for line in raw.decode("utf-8").splitlines() if line.strip()]
    report = summarize(rows)
    report["review_sha256"] = hashlib.sha256(raw).hexdigest()
    print(json.dumps(report, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
