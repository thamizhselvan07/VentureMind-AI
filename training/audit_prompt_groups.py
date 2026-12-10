"""Hash-only lexical prompt grouping and exact-answer preference consistency audit.

No semantic-family, label-quality, or held-out leakage clearance is implied.
Usage: python training/audit_prompt_groups.py EXPORT.jsonl REPORT.json
       python training/audit_prompt_groups.py --self-test
"""
import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import unicodedata


def sha(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def canonical(row):
    return sha(json.dumps(row, sort_keys=True, ensure_ascii=False, separators=(',', ':')))


def normalize(text):
    return ' '.join(unicodedata.normalize('NFKC', text).casefold().split())


def components(graph):
    """Iterative Kosaraju; stable order and no recursion depth dependence."""
    nodes = set(graph)
    nodes.update(v for values in graph.values() for v in values)
    seen, order = set(), []
    for start in sorted(nodes):
        if start in seen:
            continue
        stack = [(start, False)]
        while stack:
            node, done = stack.pop()
            if done:
                order.append(node)
            elif node not in seen:
                seen.add(node)
                stack.append((node, True))
                stack.extend((n, False) for n in sorted(graph.get(node, ()), reverse=True) if n not in seen)
    reverse = defaultdict(set)
    for node, values in graph.items():
        for value in values:
            reverse[value].add(node)
    seen, result = set(), []
    for start in reversed(order):
        if start in seen:
            continue
        stack, group = [start], []
        while stack:
            node = stack.pop()
            if node in seen:
                continue
            seen.add(node)
            group.append(node)
            stack.extend(sorted(reverse[node] - seen, reverse=True))
        result.append(sorted(group))
    return sorted(result)


def analyze_group(rows):
    edges, graph = defaultdict(list), defaultdict(set)
    for row in rows:
        c, r = row['chosen_sha256'], row['rejected_sha256']
        edges[(c, r)].append(row['export_line_1based'])
        graph[c].add(r)
    reversed_pairs = [
        {'answer_sha256': [a, b], 'forward_rows': edges[a, b], 'reverse_rows': edges[b, a]}
        for a, b in sorted(edges) if a < b and (b, a) in edges
    ]
    cyclic = []
    for group in components(graph):
        if len(group) == 1 and (group[0], group[0]) not in edges:
            continue
        members = set(group)
        cyclic.append({'answer_sha256': group, 'edges': [
            {'chosen_sha256': a, 'rejected_sha256': b, 'rows': edges[a, b]}
            for a, b in sorted(edges) if a in members and b in members]})
    return {'reversed_pairs': reversed_pairs, 'cyclic_strongly_connected_components': cyclic}


def summarize(groups):
    duplicates = []
    for prompt, rows in sorted(groups.items()):
        if len(rows) > 1:
            duplicates.append({'prompt_sha256': prompt, 'size': len(rows), 'rows': rows, **analyze_group(rows)})
    sizes = Counter(map(len, groups.values()))
    return {
        'unique_prompt_groups': len(groups),
        'duplicate_prompt_groups': len(duplicates),
        'rows_in_duplicate_groups': sum(g['size'] for g in duplicates),
        'repeated_prompt_occurrences_extra': sum(g['size'] - 1 for g in duplicates),
        'group_size_histogram': dict(sorted(sizes.items())),
        'max_group_size': max(sizes, default=0),
        'groups_with_reversed_preferences': sum(bool(g['reversed_pairs']) for g in duplicates),
        'reversed_preference_pair_count': sum(len(g['reversed_pairs']) for g in duplicates),
        'groups_with_preference_cycles': sum(bool(g['cyclic_strongly_connected_components']) for g in duplicates),
        'duplicate_groups': duplicates,
    }


def audit(path):
    modes = {'raw_exact': defaultdict(list), 'nfkc_casefold_whitespace': defaultdict(list)}
    raw_hash, hashes = hashlib.sha256(), []
    self_edges = []
    placeholder_refs = defaultdict(list)
    with Path(path).open('rb') as stream:
        for number, line in enumerate(stream, 1):
            raw_hash.update(line)
            if not line.strip():
                continue
            row = json.loads(line)
            p, c, r = (row[k] for k in ('rephrased_prompt', 'chosen', 'rejected'))
            if not all(isinstance(value, str) for value in (p, c, r)):
                raise ValueError(f'Expected string preference fields at export line {number}')
            rh = canonical(row)
            hashes.append(rh)
            ref = {'export_line_1based': number, 'canonical_row_sha256': rh,
                   'chosen_sha256': sha(c), 'rejected_sha256': sha(r)}
            if c == r:
                self_edges.append(ref)
            if p.strip().casefold() in {'', 'n/a', 'na', 'none', 'null'}:
                placeholder_refs[sha(p)].append(number)
            modes['raw_exact'][sha(p)].append(ref)
            modes['nfkc_casefold_whitespace'][sha(normalize(p))].append(ref)
    return {
        'version': 'prompt-preference-groups-v1',
        'rows': len(hashes), 'raw_sha256': raw_hash.hexdigest(),
        'canonical_content_sha256': sha('\n'.join(sorted(hashes)) + '\n'),
        'methods': {
            'prompt_field': 'rephrased_prompt',
            'raw_exact': 'SHA256 of exact UTF-8 prompt string.',
            'nfkc_casefold_whitespace': 'NFKC then Unicode casefold then split/join whitespace, SHA256 of UTF-8.',
            'answers': 'Exact UTF-8 answer SHA256 in BOTH prompt modes; edge chosen -> rejected.',
            'row_hash': 'Sorted-key compact ensure_ascii=False JSON UTF-8 SHA256.',
            'canonical_content': 'Sorted row hashes preserving multiplicity, newline joined with trailing newline, SHA256.',
            'cycle': 'Strongly connected components with >=2 answer nodes, or self edges. Includes reversed pairs; SCC size >=3 does not alone prove a simple cycle >=3.',
            'row_reference': '1-based physical export line; no raw prompts or answers included.',
            'placeholder_candidates': 'Prompt strip/casefold equals empty, n/a, na, none or null; lexical review candidates, not automatic deletions.',
        },
        'limitations': [
            'Lexical grouping only; paraphrase, translation, source-family and final-test leakage clearance remain pending.',
            'No recursive JSON decoding or semantic answer equivalence; exact-string graph consistency does not validate labels, arithmetic, provenance or Tamil quality.',
            'Normalized prompt collisions may collapse distinctions; any detected conflict needs row review.',
        ],
        'identical_chosen_rejected_rows': self_edges,
        'literal_placeholder_candidate_rows': sum(map(len, placeholder_refs.values())),
        'literal_placeholder_candidate_groups': [{'prompt_sha256': key, 'rows_1based': values} for key, values in sorted(placeholder_refs.items())],
        'modes': {name: summarize(groups) for name, groups in modes.items()},
    }


def self_test():
    def refs(pairs):
        return [{'export_line_1based': i, 'chosen_sha256': sha(a), 'rejected_sha256': sha(b)} for i, (a, b) in enumerate(pairs, 1)]
    assert normalize(' Ａ\tB\n') == normalize('a b')
    assert len(analyze_group(refs([('a', 'b'), ('b', 'a')]))['reversed_pairs']) == 1
    assert len(analyze_group(refs([('a', 'b'), ('b', 'c'), ('c', 'a')]))['cyclic_strongly_connected_components']) == 1
    assert not analyze_group(refs([('a', 'b'), ('a', 'c'), ('b', 'c')]))['cyclic_strongly_connected_components']
    assert len(analyze_group(refs([('a', 'a')]))['cyclic_strongly_connected_components']) == 1
    print('5 synthetic checks passed: normalization, reverse pair, three-node cycle, acyclic graph, self edge')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('export', nargs='?')
    parser.add_argument('report', nargs='?')
    parser.add_argument('--self-test', action='store_true')
    args = parser.parse_args()
    if args.self_test:
        self_test()
    else:
        if not args.export or not args.report:
            parser.error('export and report are required')
        report = audit(args.export)
        Path(args.report).write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
        print(json.dumps({name: {key: value for key, value in summary.items() if key != 'duplicate_groups'} for name, summary in report['modes'].items()}, indent=2))
