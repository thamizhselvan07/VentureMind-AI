"""Validate the review-only V2 row 3 correction in memory; never write rows."""
import hashlib
import json
import sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path


def digest(row):
    return hashlib.sha256(json.dumps(row, sort_keys=True, ensure_ascii=False,
                                   separators=(",", ":")).encode()).hexdigest()


def validate(export):
    proposal = json.loads(Path(__file__).with_name("v2_row3_review_v1.json").read_text())
    raw = Path(export).read_bytes()
    if hashlib.sha256(raw).hexdigest() != proposal["export_raw_sha256"]:
        raise ValueError("Export differs from reviewed artifact")
    rows = [json.loads(line) for line in raw.splitlines() if line.strip()]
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
        column = change["column"]
        if restored[column].count(change["after"]) != 1:
            raise ValueError("Reverse replacement must be unique")
        restored[column] = restored[column].replace(change["after"], change["before"], 1)
    if restored != row or edited["enhanced_prompt"] != row["enhanced_prompt"]:
        raise ValueError("Preservation check failed")
    if digest(edited) != proposal["proposed_row_canonical_sha256"]:
        raise ValueError("Proposed row hash differs")
    # Preserve the complete existing schedule and its arithmetic checks verbatim.
    def schedule(text):
        return text.split("## 3. Cash Flow Schedule", 1)[1].split("## 4.", 1)[0]
    if schedule(edited["enhanced_completion"]) != schedule(row["enhanced_completion"]):
        raise ValueError("Clean schedule changed")
    D = Decimal
    fee = D("500000") * D("0.02")
    after_fee = D("15000") - fee
    m1 = after_fee + D("10000")
    m2 = m1 - D("12000")
    observed = dict(fee=str(fee.quantize(D('1'))), opening_cash='15000',
                    opening_after_fee=str(after_fee.quantize(D('1'))),
                    month1_close=str(m1.quantize(D('1'))),
                    month2_close=str(m2.quantize(D('1'))),
                    opening_fee_percent_rounded=str((fee / D('15000') * 100).quantize(D('.01'), rounding=ROUND_HALF_UP)),
                    aggregate_month1_fee_percent=str((fee / D('25000') * 100).quantize(D('1'))))
    if observed != proposal['independent_expected_values']:
        raise ValueError("Independent Decimal calculation failed")
    # Boundary is a cash balance after both fee and extra spending, before inflow.
    for extra, expected in [('4999.99', '.01'), ('5000', '0'), ('5000.01', '-.01')]:
        if D('15000') - fee - D(extra) != D(expected):
            raise ValueError("Cash-flow boundary failed")
    if Path(export).read_bytes() != raw:
        raise ValueError("Export changed during validation")
    return dict(validation_passed=True, review_only=True, export_rows=len(rows),
                training_rows_changed=0, proposed_rows=1,
                replacement_count=len(proposal['changes']),
                independent_decimal_checks=10, native_tamil_review='pending',
                externally_source_backed=False,
                proposed_row_canonical_sha256=digest(edited))


if __name__ == '__main__':
    print(json.dumps(validate(sys.argv[1]), indent=2))
