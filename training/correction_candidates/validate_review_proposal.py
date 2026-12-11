"""Check provenance and reversible edits only; never certify content quality."""
import hashlib
import json
import sys
from pathlib import Path


def digest(row):
    return hashlib.sha256(json.dumps(row, sort_keys=True, ensure_ascii=False,
                                   separators=(',', ':')).encode()).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def validate(export, proposal_path):
    raw = Path(export).read_bytes()
    proposal = json.loads(Path(proposal_path).read_text())
    require(hashlib.sha256(raw).hexdigest() == proposal['export_raw_sha256'], 'Export hash differs')
    rows = [json.loads(line) for line in raw.splitlines() if line.strip()]
    line = proposal['export_line_1based']
    require(type(line) is int and 1 <= line <= len(rows), 'Invalid row index')
    row = rows[line - 1]
    require(digest(row) == proposal['parent_row_canonical_sha256'], 'Parent row differs')
    edited = dict(row)
    require(bool(proposal['changes']), 'No substantive edits supplied')
    for change in proposal['changes']:
        key, before, after = change['column'], change['before'], change['after']
        require(key == 'enhanced_completion', 'Only completion edits allowed')
        require(isinstance(before, str) and isinstance(after, str) and bool(before) and bool(after), 'Empty or nontext edit')
        require(edited[key].count(before) == 1 and after not in edited[key], 'Edit is not unique and new')
        edited[key] = edited[key].replace(before, after, 1)
    require(digest(edited) == proposal['proposed_row_canonical_sha256'], 'Proposed hash differs')
    restored = dict(edited)
    for change in reversed(proposal['changes']):
        key = change['column']
        require(restored[key].count(change['after']) == 1, 'Reverse edit ambiguous')
        restored[key] = restored[key].replace(change['after'], change['before'], 1)
    require(restored == row, 'Restoration differs')
    require(edited['enhanced_prompt'] == row['enhanced_prompt'], 'Prompt changed')
    require(Path(export).read_bytes() == raw, 'Source export changed')
    return dict(passed=True, export_rows=len(rows), reversible_edits=len(proposal['changes']),
                training_rows_changed=0, content_quality_certified=False,
                model_accuracy_measured=False, proposed_row_sha256=digest(edited))


if __name__ == '__main__':
    print(json.dumps(validate(*sys.argv[1:]), indent=2))
