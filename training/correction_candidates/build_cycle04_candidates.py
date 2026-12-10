"""Reproduce review-only candidates from exact exports; never write training rows."""
import hashlib
import json
import sys
from decimal import Decimal as D
from pathlib import Path


def digest(row):
    return hashlib.sha256(json.dumps(row, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode()).hexdigest()


def read(path, expected):
    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError('Export hash mismatch')
    return [json.loads(line) for line in raw.splitlines() if line.strip()]


def candidates(v2, v6):
    v2hash = '674d1f4c0088c23ee65eae5ebf69fd3cfaa1917d83a5d71f82788a42d7d86b7b'
    v6hash = '5c8461db3b5f7d73907594678f278fc207d263e8d392b2b6e2a1b6109163d618'
    a = read(v2, v2hash)[5]
    b = dict(a)
    changes = []
    for label, fixed, units, suffix in [('Total Loss', 'Fixed Costs', 'Units', 'loss/month'),
                                       ('மொத்த நஷ்டம்', 'நிலையான செலவுகள்', 'அலகுகள்', 'நஷ்டம்/மாதம்')]:
        before = r'\text{' + label + r'} = (\text{' + units + r'} \times CM) + \text{' + fixed + '}'
        after = r'\text{' + label + r'} = \text{' + fixed + r'} - (\text{' + units + r'} \times CM)'
        changes.append((before, after))
        before = r'\text{' + label + r'} = (5,000 \times -₹10) + ₹2,00,000 = -₹50,000 + ₹2,00,000 = ₹2,50,000 \text{ ' + suffix + '}'
        after = r'\text{' + label + r'} = ₹2,00,000 - (5,000 \times -₹10) = ₹2,00,000 + ₹50,000 = ₹2,50,000 \text{ ' + suffix + '}'
        changes.append((before, after))
    for before, after in changes:
        if b['enhanced_completion'].count(before) != 1:
            raise ValueError('Unexpected formula occurrence')
        b['enhanced_completion'] = b['enhanced_completion'].replace(before, after, 1)
    restored = dict(b)
    for before, after in reversed(changes):
        restored['enhanced_completion'] = restored['enhanced_completion'].replace(after, before, 1)
    assert restored == a and b['enhanced_prompt'] == a['enhanced_prompt']
    # Independent signed-profit and loss checks, plus capacity feasibility threshold.
    expected = []
    for units in (D(0), D(1), D(4999), D(5000)):
        profit = units * (D(450)-D(460)) - D(200000)
        loss = D(200000) - units * (D(450)-D(460))
        assert profit == -loss and loss > 0
        expected.append({'units': str(units), 'profit': str(profit), 'loss': str(loss)})
    assert D(5000)*(D(450)-D(410))-D(200000) == 0
    assert D(5000)*(D(450)-D('410.01'))-D(200000) == -50
    assert D(5000)*(D(450)-D('409.99'))-D(200000) == 50
    first = {'version': 'v2-row6-formula-review-v1', 'dataset_id': '8cc14931-a46f-4378-b4ca-a5cb9030c52f',
             'export_line_1based': 6, 'export_raw_sha256': v2hash,
             'parent_row_canonical_sha256': digest(a), 'proposed_row_canonical_sha256': digest(b),
             'changes': [{'column': 'enhanced_completion', 'before': x, 'after': y} for x,y in changes],
             'independent_checks': expected, 'capacity_boundary_variable_cost': '410',
             'validation': 'Four exact reversible edits; seven Decimal scenario checks passed.',
             'unresolved': ['Accounting recognition and hypothetical 12-month schedule need qualified/source-backed review.',
                            'Budget variance conclusion assumes identical revenue and exhaustive cost scope; actual numbers unavailable.',
                            'English likely different segments claim is unsupported; retain hypothesis rather than conclusion.',
                            'Positive contribution alone is insufficient at capacity: cost must be at most410 at price450 with stated fixed costs/capacity.']}
    a = read(v6, v6hash)[48]
    b = dict(a)
    # Only split this inspected row with exact section delimiters. No corpus-wide repair.
    start = '### Chosen Answer (தேர்ந்தெடுக்கப்பட்ட பதில்)\n\n'
    sep = '\n\n***\n\n### Rejected Answer (நிராகரிக்கப்பட்ட பதில்)\n\n'
    if not a['chosen'].startswith(start) or a['chosen'].count(sep)!=1 or a['rejected'].count(sep)!=1:
        raise ValueError('Unexpected preference sections')
    b['rephrased_prompt'] = a['enhanced_prompt']
    b['chosen'] = a['chosen'][len(start):].split(sep)[0]
    b['rejected'] = a['rejected'].split(sep)[1]
    assert '### Rejected Answer' not in b['chosen'] and '### Chosen Answer' not in b['rejected']
    assert D(50)*D(25)*(D('.10')-D('.02'))*D(2000)==200000
    assert D(50000)/D(200000)==D('.25')
    assert D('.25')*D(25)==D('6.25')
    second = {'version': 'v6-row49-extraction-review-v1', 'dataset_id':'ccf30488-3f21-4e60-958c-9a2b06f9c276',
              'parent_run':'3345d106-914a-4420-8fb9-57031c773c91','export_line_1based':49,
              'export_raw_sha256':v6hash,'parent_row_canonical_sha256':digest(a),'proposed_row_canonical_sha256':digest(b),
              'operations':['Copy enhanced_prompt into mapped rephrased_prompt for this row only.',
                            'Chosen: retain first answer section from chosen field, excluding category heading.',
                            'Rejected: retain second answer section from rejected field, excluding category heading.'],
              'field_hashes':{k:{'before':hashlib.sha256(a[k].encode()).hexdigest(),'after':hashlib.sha256(b[k].encode()).hexdigest()} for k in ['rephrased_prompt','chosen','rejected']},
              'independent_arithmetic':{'revenue_gain':'200000','revenue_based_recovery_months':'.25','working_days':'6.25'},
              'unresolved':['Chosen still overclaims immediate viability; actual cash payback requires incremental costs, collections and demand assumptions.',
                            'Native Tamil fluency/meaning and both preference labels need human review.',
                            'Alternative prompt source lineage and semantic family leakage unverified.',
                            'Actual trainer preprocessing/split is unknown; no causal claim about platform performance.']}
    for r in (first, second):
        r.update(status='partial_review_only_not_training_ready', training_rows_changed=0,
                 human_reviewed_rows=0, native_tamil_review='pending', final_test_accessed=False,
                 external_provenance='Supplied hypothetical scenario only; not externally verified.')
    return first, second


if __name__ == '__main__':
    results = candidates(sys.argv[1], sys.argv[2])
    root = Path(__file__).parent
    for name, result in zip(('v2_row6_formula_review_v1.json','v6_row49_extraction_review_v1.json'), results):
        (root/name).write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n')
    print('Two review-only proposals reproduced; ten Decimal scenarios passed; training rows unchanged.')
