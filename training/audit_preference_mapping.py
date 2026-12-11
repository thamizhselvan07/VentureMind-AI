"""Read-only prompt-mapping and nested answer-section audit; never repair rows."""
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                   separators=(',', ':')).encode()).hexdigest()


def placeholder(value):
    return not isinstance(value, str) or value.strip().casefold() in {'', 'n/a', 'na', 'none', 'null'}


def dual_sections(value):
    if not isinstance(value, str):
        return False
    return all(re.search(r'^\s*(?:#{1,6}\s*|\*\*\s*)' + label + r'\s+(?:Answer|Response)\b',
                         value, re.I | re.M) for label in ('Chosen', 'Rejected'))


def audit(path):
    raw = Path(path).read_bytes()
    rows = [json.loads(line) for line in raw.splitlines() if line.strip()]
    counts, refs, sources = Counter(), [], Counter()
    for i, row in enumerate(rows, 1):
        flags = []
        if placeholder(row.get('rephrased_prompt')):
            flags.append('mapped_prompt_placeholder')
            sources[str(row.get('expand_row_source'))] += 1
            if not placeholder(row.get('enhanced_prompt')):
                flags.append('alternative_prompt_present_not_validated')
        for field in ('chosen', 'rejected'):
            if dual_sections(row.get(field)):
                flags.append(field + '_contains_both_answer_headings')
        counts.update(flags)
        if flags:
            refs.append({'export_line_1based': i, 'canonical_row_sha256': digest(row), 'flags': flags})
    return {'version': 'preference-mapping-audit-v2', 'rows': len(rows),
            'raw_sha256': hashlib.sha256(raw).hexdigest(),
            'canonical_content_sha256': hashlib.sha256(('\n'.join(sorted(map(digest, rows)))+'\n').encode()).hexdigest(),
            'recorded_mapping': {'prompt': 'rephrased_prompt', 'chosen': 'chosen', 'rejected': 'rejected'},
            'counts': dict(counts), 'placeholder_sources': dict(sources),
            'flagged_rows': refs, 'training_rows_changed': 0,
            'limitations': ['Processed export is not proof of effective trainer split or preprocessing.',
                           'Alternative prompts need row-level semantic/provenance review; no global remapping is approved.',
                           'Heading detector is a lexical screen, not a dataset-wide semantic error rate.',
                           'No final-test content accessed. Native Tamil and human preference review pending.']}


if __name__ == '__main__':
    if sys.argv[1:] == ['--self-test']:
        assert placeholder(' N/A ') and placeholder(None) and not placeholder('Explain N/A')
        assert dual_sections('### Chosen Answer\na\n### Rejected Answer\nb')
        assert not dual_sections('Discuss Chosen Answer and Rejected Answer labels.')
        assert not dual_sections('### Chosen Answer\na')
        assert dual_sections('**Chosen Response:**\na\n**Rejected Response:**\nb')
        print('5 mapping/detection checks passed')
    else:
        report = audit(sys.argv[1])
        Path(sys.argv[2]).write_text(json.dumps(report, indent=2)+'\n')
        print(json.dumps({k:v for k,v in report.items() if k != 'flagged_rows'}))
