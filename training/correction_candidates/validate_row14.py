"""Validate a review-only row14 patch in memory; never write training rows."""
import hashlib
import json
import sys
from decimal import Decimal, ROUND_CEILING
from pathlib import Path


def digest(row):
    return hashlib.sha256(json.dumps(row, sort_keys=True, ensure_ascii=False,
                                   separators=(",", ":")).encode()).hexdigest()


def minimum(price, cost):
    contribution = Decimal(price) - Decimal(cost)
    if contribution <= 0:
        return None
    return int((Decimal("150000") / contribution).to_integral_value(rounding=ROUND_CEILING))


def validate(export):
    proposal = json.loads(Path(__file__).with_name("row14_review_v1.json").read_text())
    raw = Path(export).read_bytes()
    if hashlib.sha256(raw).hexdigest() != proposal["export_raw_sha256"]:
        raise ValueError("Export differs from reviewed artifact")
    rows = [json.loads(line) for line in raw.decode().splitlines() if line.strip()]
    row = rows[proposal["export_line_1based"] - 1]
    if digest(row) != proposal["parent_row_canonical_sha256"]:
        raise ValueError("Parent row differs")
    edited = dict(row)
    for change in proposal["changes"]:
        before, after = change["before"], change["after"]
        text = edited[change["column"]]
        if text.count(before) != 1 or after in text:
            raise ValueError("Replacement must be unique and new")
        edited[change["column"]] = text.replace(before, after, 1)
    restored = dict(edited)
    for change in reversed(proposal["changes"]):
        restored[change["column"]] = restored[change["column"]].replace(change["after"], change["before"], 1)
    if restored != row or edited["enhanced_prompt"] != row["enhanced_prompt"]:
        raise ValueError("Preservation check failed")
    if digest(edited) != proposal["proposed_row_canonical_sha256"]:
        raise ValueError("Proposed row hash differs")
    cases = [("40", "18", 6819), ("25", "18", 21429),
             ("40", "23", 8824), ("40", "40", None),
             ("40", "41", None), ("25", "25", None)]
    for price, cost, expected in cases:
        if minimum(price, cost) != expected:
            raise ValueError("Independent arithmetic failed")
        if expected is not None:
            contribution = Decimal(price) - Decimal(cost)
            if not ((expected - 1) * contribution < 150000 <= expected * contribution):
                raise ValueError("Integer minimality failed")
    if (Decimal("40") - Decimal("18")) / Decimal("40") != Decimal("0.55"):
        raise ValueError("Contribution rate failed")
    if Path(export).read_bytes() != raw:
        raise ValueError("Export changed during validation")
    return dict(validation_passed=True, review_only=True, export_rows=len(rows),
                training_rows_changed=0, proposed_rows=1, replacement_count=1,
                arithmetic_cases=len(cases), minimum_at_price40_cost23=8824,
                native_tamil_review="pending", externally_source_backed=False)


if __name__ == "__main__":
    print(json.dumps(validate(sys.argv[1]), indent=2))
