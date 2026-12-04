"""Validate a review-only patch in memory; never write or upload training rows.

Usage: python training/correction_candidates/validate_row8_v2.py EXPORT_JSONL
"""
import hashlib
import json
import sys
from decimal import Decimal, ROUND_CEILING
from pathlib import Path


def digest(row):
    return hashlib.sha256(json.dumps(row, sort_keys=True, ensure_ascii=False,
                                   separators=(",", ":")).encode()).hexdigest()


def validate(export):
    proposal = json.loads(Path(__file__).with_name("row8_review_v2.json").read_text())
    prior = json.loads(Path(__file__).with_name("row8_review_v1.json").read_text())
    if proposal["changes"][:len(prior["changes"])] != prior["changes"]:
        raise ValueError("V1 changes not preserved")
    raw = Path(export).read_bytes()
    if hashlib.sha256(raw).hexdigest() != proposal["export_raw_sha256"]:
        raise ValueError("Export hash differs from reviewed artifact")
    rows = [json.loads(line) for line in raw.decode().splitlines() if line.strip()]
    row = rows[proposal["export_line_1based"] - 1]
    if digest(row) != proposal["parent_row_canonical_sha256"]:
        raise ValueError("Parent row hash differs")
    edited = dict(row)
    for change in proposal["changes"]:
        before, after = change["before"], change["after"]
        text = edited[change["column"]]
        if text.count(before) != 1 or after in text:
            raise ValueError("Replacement must match exactly once and be new")
        edited[change["column"]] = text.replace(before, after, 1)
    if edited["enhanced_prompt"] != row["enhanced_prompt"]:
        raise ValueError("Prompt changed")
    # Reversing every replacement must recover the complete original row.
    restored = dict(edited)
    for change in reversed(proposal["changes"]):
        restored[change["column"]] = restored[change["column"]].replace(change["after"], change["before"], 1)
    if restored != row or digest(edited) != proposal["proposed_row_canonical_sha256"]:
        raise ValueError("Patch integrity failed")
    fixed, contribution, days = Decimal("65000"), Decimal("60"), Decimal("30")
    monthly = (fixed / contribution).to_integral_value(rounding=ROUND_CEILING)
    uniform_daily = (monthly / days).to_integral_value(rounding=ROUND_CEILING)
    if (monthly, uniform_daily, Decimal("36")*days*contribution-fixed) != (1084, 37, -200):
        raise ValueError("Independent arithmetic failed")
    for forbidden in ("20-25%", "25%", "اگر", "வினைல் விலை", "₹120 மட்டுமே செலவிடத் தயாராக"):
        if forbidden in edited["enhanced_completion"]:
            raise ValueError("Targeted defect remains: " + forbidden)
    for cost, expected in ((Decimal("0"), Decimal("1084")), (Decimal("30"), Decimal("2167"))):
        result = (fixed / (contribution - cost)).to_integral_value(rounding=ROUND_CEILING)
        if result != expected:
            raise ValueError("Conditional delivery arithmetic failed")
    if any(contribution - cost > 0 for cost in (Decimal("60"), Decimal("70"))):
        raise ValueError("Nonpositive contribution boundary failed")
    if Path(export).read_bytes() != raw:
        raise ValueError("Export changed during validation")
    return {"validation_passed": True, "review_only": True, "training_rows_changed": 0,
            "proposed_rows": 1, "replacement_count": len(proposal["changes"]),
            "monthly_minimum": str(monthly), "uniform_daily_minimum": str(uniform_daily),
            "export_rows": len(rows), "human_review": "pending"}


if __name__ == "__main__":
    print(json.dumps(validate(sys.argv[1]), indent=2))
