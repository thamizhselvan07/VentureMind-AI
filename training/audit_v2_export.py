"""Reproduce structural/targeted V2 audit, never transform training rows.

Usage: python training/audit_v2_export.py V2_JSONL V1_JSONL OUTPUT_JSON
"""
import hashlib
import json
import re
import sys
import unicodedata
from collections import Counter
from decimal import Decimal
from pathlib import Path


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(row):
    return json.dumps(row, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()


def norm(text):
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", text).casefold()).strip()


def audit(v2, v1):
    raw = Path(v2).read_bytes()
    rows = [json.loads(line) for line in raw.splitlines() if line.strip()]
    oldraw = Path(v1).read_bytes()
    old = [json.loads(line) for line in oldraw.splitlines() if line.strip()]
    hashes = [sha(canonical(r)) for r in rows]
    pairs = sum(all(isinstance(r.get(c), str) and r[c].strip() for c in ("enhanced_prompt", "enhanced_completion")) for r in rows)
    prompts = [norm(r['enhanced_prompt']) for r in rows]
    oldprompts = set(norm(r['enhanced_prompt']) for r in old)
    structure = {c: Counter() for c in ('enhanced_prompt', 'enhanced_completion')}
    scripts = {c: Counter() for c in structure}
    for r in rows:
        for c in structure:
            try:
                obj = json.loads(r[c]); kind = 'full_json_' + type(obj).__name__
            except ValueError:
                kind = 'text_not_full_json'
            structure[c][kind] += 1
            tamil = bool(re.search(r'[\u0b80-\u0bff]', r[c]))
            latin = bool(re.search(r'[A-Za-z]', r[c]))
            scripts[c]['Tamil_and_Latin' if tamil and latin else 'Tamil_only' if tamil else 'Latin_without_Tamil' if latin else 'neither'] += 1
    findings = []
    def finding(line, kind, excerpt, text, correction):
        assert excerpt in rows[line-1]['enhanced_completion']
        findings.append(dict(export_line_1based=line, canonical_row_sha256=hashes[line-1], type=kind,
                             exact_completion_excerpt=excerpt, finding=text, correction_direction=correction))
    finding(2, 'misleading_effective_cost_label', 'Effective Rate on Usable Funds',
            'The stated 60000/(295000*2)=10.17% is an annualized interest-only/net-proceeds ratio. It excludes the 5000 fee from total borrowing cost and is not a cash-flow IRR/APR; repayment timing is unspecified. Correct requested cash-received and simple-interest answers remain intact.',
            'Label the ratio narrowly or omit it; if reporting fee-inclusive simple annualized cost, disclose 65000/(295000*2)=11.0169% under an explicit approximation and do not call it APR. Obtain repayment timing for a cash-flow rate.')
    finding(2, 'unjustified_defect_framing', 'A critical defect in the loan structure is the **timing of the processing fee deduction**.',
            'An explicitly disclosed upfront fee is a loan term, not by itself a verified structural defect. The prompt only asks received cash and simple interest. The answer imports development-defect framing into the business response.',
            'State the cash-flow consequence neutrally and distinguish missing information or an accounting error from a disclosed fee.')
    finding(3, 'opening_cash_denominator', 'reduces the opening cash buffer by 40% (₹10,000 fee vs ₹25,000 available)',
            'Opening cash is 15000; 25000 includes a later Month1 inflow. The 40% fraction uses aggregate monthly available cash, not opening cash. A fee paid before the inflow consumes 66.6667% of opening cash and leaves5000.',
            'Keep the correct monthly balances but label the denominator and sequence explicitly; upfront pre-inflow cash and total monthly availability differ.')
    checks = {
        'row1_profit_including_outsource_extra': 1000*(1200-800)+100*(1200-800-500)-150000,
        'row2_net_cash_received': 300000-5000,
        'row2_two_year_simple_interest': Decimal('300000')*Decimal('0.10')*2,
        'row2_interest_only_annualized_net_proceeds_percent': Decimal('60000')/(Decimal('295000')*2)*100,
        'row2_fee_inclusive_simple_annualized_approximation_percent': Decimal('65000')/(Decimal('295000')*2)*100,
        'row3_fee': Decimal('500000')*Decimal('0.02'),
        'row3_month1_close_under_stated_assumptions': 15000+10000-10000,
        'row3_month2_close_under_stated_assumptions': 15000-12000,
        'row3_fee_share_of_opening_cash_percent': Decimal('10000')/Decimal('15000')*100}
    assert checks['row1_profit_including_outsource_extra'] == 240000
    assert checks['row2_net_cash_received'] == 295000
    assert checks['row2_two_year_simple_interest'] == 60000
    assert checks['row3_fee'] == 10000
    assert checks['row3_month1_close_under_stated_assumptions'] == 15000
    assert checks['row3_month2_close_under_stated_assumptions'] == 3000
    assert Path(v2).read_bytes() == raw and Path(v1).read_bytes() == oldraw
    return dict(version='v2-live-export-audit-v1', checked_date='2026-12-10',
        dataset_id='8cc14931-a46f-4378-b4ca-a5cb9030c52f', dataset_version='VentureMind V2 targeted repair pilot',
        source='Actual live export provided to workspace by parent via Adaption download tool; not a metadata-only count',
        row_count=len(rows), export_columns=sorted(set().union(*(r.keys() for r in rows))),
        raw_sha256=sha(raw), canonical_content_sha256=sha(('\n'.join(sorted(hashes))+'\n').encode()),
        canonicalization='Compact sorted-key UTF-8 JSON per row (ensure_ascii=False); hash each row; sort row hashes preserving multiplicity; join with newline and trailing newline; SHA256.',
        nonempty_prompt_completion_pairs=pairs, duplicate_canonical_rows=len(rows)-len(set(hashes)),
        unique_normalized_prompts=len(set(prompts)), duplicate_normalized_prompts=len(prompts)-len(set(prompts)),
        cross_v1_exact_normalized_prompt_match_rows=[i+1 for i,p in enumerate(prompts) if p in oldprompts],
        v1_reference_raw_sha256=sha(oldraw),
        column_representation_counts={c:dict(count) for c,count in structure.items()},
        script_presence_counts={c:dict(count) for c,count in scripts.items()},
        script_count_limitation='Script presence is not requested-language compliance or fluency; no human Tamil review.',
        rows_with_http_url=sum(bool(re.search(r'https?://',r['enhanced_prompt']+'\n'+r['enhanced_completion'])) for r in rows),
        development_defect_phrase_count=sum(bool(re.search(r'development defects?|verified development',r['enhanced_completion'],re.I)) for r in rows),
        provenance='Source Packet labels in inspected rows are fictional scenario attributions, not verified external provenance. Two columns lack original source metadata and license lineage.',
        assistant_review=dict(fully_read_rows=[1,2,3], selection='First three consecutive rows; nonrandom, not a dataset-wide error estimate',
             row_hashes=[dict(export_line_1based=i,canonical_row_sha256=hashes[i-1]) for i in (1,2,3)],
             preserved_correct_content='Row1 conditional profit240000; row2 received295000/interest60000; row3 conditional balances15000/3000 are arithmetically correct.',
             human_reviewed_rows=0,human_review_denominator=len(rows),native_tamil_review='pending'),
        findings=findings, independent_calculations={k:str(v) for k,v in checks.items()},
        leakage_limitation='Only exact normalized V1 prompt overlap checked. No final packets accessed; semantic, family, translated and source leakage unverified.',
        schema_limitation='No uniform JSON answer schema was required by inspected prompts; prose completions are not automatically failures. Training-column transformation still needs verification.',
        training_rows_changed=0, model_accuracy='not measured', training_ready=False,
        next_step='Preserve correct arithmetic; review and correct misleading cost/denominator/defect language, audit broader rows and family leakage, obtain native Tamil review and checkpoint-matched development evidence before successor training.',
        script_sha256=sha(Path(__file__).read_bytes()))


if __name__ == '__main__':
    report=audit(sys.argv[1],sys.argv[2])
    with Path(sys.argv[3]).open('x',encoding='utf-8') as out:
        json.dump(report,out,ensure_ascii=False,indent=2);out.write('\n')
    print(json.dumps({k:report[k] for k in ('row_count','nonempty_prompt_completion_pairs','duplicate_canonical_rows','duplicate_normalized_prompts','raw_sha256','canonical_content_sha256')}))
