"""Validate the review-only coffee cost-scope correction without writing rows."""
import hashlib
import json
import sys
from decimal import Decimal as D, ROUND_CEILING
from pathlib import Path


def digest(row):
    return hashlib.sha256(json.dumps(row, sort_keys=True, ensure_ascii=False,
                                   separators=(',', ':')).encode()).hexdigest()


def validate(export):
    proposal = json.loads(Path(__file__).with_name('row13_review_v1.json').read_text())
    raw = Path(export).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == proposal['export_raw_sha256']
    rows = [json.loads(line) for line in raw.splitlines() if line.strip()]
    row = rows[proposal['export_line_1based'] - 1]
    assert digest(row) == proposal['parent_row_canonical_sha256']
    edited = dict(row)
    for change in proposal['changes']:
        key, before, after = change['column'], change['before'], change['after']
        assert edited[key].count(before) == 1 and after not in edited[key]
        edited[key] = edited[key].replace(before, after, 1)
    assert digest(edited) == proposal['proposed_row_canonical_sha256']
    assert edited['enhanced_prompt'] == row['enhanced_prompt']
    restored = dict(edited)
    for change in reversed(proposal['changes']):
        key = change['column']
        assert restored[key].count(change['after']) == 1
        restored[key] = restored[key].replace(change['after'], change['before'], 1)
    assert restored == row
    yield_kg = D(1) - D('.15')
    revenue = yield_kg * D(600)
    surplus = revenue - D(200)
    assert yield_kg == D('.85')
    assert revenue == D(510)
    assert surplus == D(310)
    volume = int((D(600000) / surplus).to_integral_value(rounding=ROUND_CEILING))
    assert volume == 1936 and (volume - 1) * surplus < 600000 <= volume * surplus
    # Synthetic validation cases only; not additional market evidence or train rows.
    for additional, fixed, expected in [('10', '60000', 200), ('309', '60000', 60000)]:
        cm = surplus - D(additional)
        n = int((D(fixed) / cm).to_integral_value(rounding=ROUND_CEILING))
        assert n == expected and (n - 1) * cm < D(fixed) <= n * cm
    for additional in ['310', '311']:
        assert surplus - D(additional) <= 0
    assert Path(export).read_bytes() == raw
    return {'passed': True, 'export_rows': len(rows), 'decimal_cases': 8,
            'reversible_replacements': len(proposal['changes']), 'training_rows_changed': 0,
            'native_tamil_review': 'pending', 'model_accuracy_measured': False}


if __name__ == '__main__':
    print(json.dumps(validate(sys.argv[1]), indent=2))
