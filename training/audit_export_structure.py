"""Inspect export representations without normalizing or modifying any row.

Usage: python training/audit_export_structure.py EXPORT_JSONL OUTPUT_JSON
Full-string JSON classification does not imply schema or semantic correctness.
"""
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(row):
    return json.dumps(row, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()


def classify(value):
    if not isinstance(value, str):
        return "non_string", None
    if not value.strip():
        return "empty_string", None
    try:
        parsed = json.loads(value)
    except ValueError:
        return "text_not_full_json", None
    if isinstance(parsed, dict):
        if set(("role", "content")) <= set(parsed):
            return "json_role_content_object", parsed
        if "messages" in parsed:
            return "json_messages_object", parsed
        return "json_other_object", parsed
    if isinstance(parsed, list):
        return "json_list", parsed
    return "json_scalar", parsed


def audit(path):
    raw = Path(path).read_bytes()
    rows = [json.loads(line) for line in raw.decode().splitlines() if line.strip()]
    hashes = [sha(canonical(row)) for row in rows]
    representations = {name: Counter() for name in ("enhanced_prompt", "enhanced_completion")}
    anomalies = []
    structural_candidates = []
    for index, row in enumerate(rows, 1):
        if not isinstance(row, dict):
            anomalies.append({"line": index, "issue": "non_object_export_row"})
            continue
        for name in representations:
            if name not in row:
                representations[name]["missing_column"] += 1
                anomalies.append({"line": index, "column": name, "issue": "missing_column"})
                continue
            kind, parsed = classify(row[name])
            representations[name][kind] += 1
            if kind in ("non_string", "empty_string"):
                anomalies.append({"line": index, "column": name, "issue": kind})
            if kind.startswith("json_") or (kind == "text_not_full_json" and row[name].lstrip().startswith(("{", "["))):
                item = {"export_line_1based": index, "column": name, "classification": kind,
                        "canonical_row_sha256": hashes[index - 1], "field_sha256": sha(row[name].encode()),
                        "full_json_parsed": parsed is not None}
                if isinstance(parsed, dict):
                    item["keys"] = sorted(parsed)
                    item["role"] = parsed.get("role")
                    item["content_type"] = type(parsed.get("content")).__name__
                structural_candidates.append(item)
    if Path(path).read_bytes() != raw:
        raise ValueError("Export changed during audit")
    return {"version": "export-structure-audit-v1", "dataset_id": "b4514dcf-d90e-496b-9703-3b1a5482f631",
            "dataset_version": "VentureMind Business Research TA v1", "checked_date": "2026-12-10",
            "export_source": "Recovered historical two-column export, not a fresh server export or proof of effective training transformation",
            "row_count": len(rows), "raw_sha256": sha(raw),
            "canonical_content_sha256": sha(("\n".join(sorted(hashes)) + "\n").encode()),
            "duplicate_canonical_rows": len(rows) - len(set(hashes)),
            "column_representation_counts": {k: dict(v) for k, v in representations.items()},
            "empty_missing_nonstring_anomalies": anomalies,
            "json_or_json_prefix_candidates": structural_candidates,
            "script_sha256": sha(Path(__file__).read_bytes()),
            "assistant_inspection": {"rows": [19], "scope": "Complete prompt and completion inspected for serialization only",
                "finding": "Row19 prompt contains two successive JSON documents: a user-message list followed by metadata, so it is not one full JSON value. Completion is a JSON-serialized assistant role/content object. Its content is a short follow-up question rather than a business calculation. This contrasts with ordinary text completions and requires intended encoding/training-column review.",
                "normalization_decision": "Unresolved. Do not strip wrappers automatically: verify intended source format, provenance, chat/instruction encoding and actual platform column transformation first.",
                "not_proven": "No claim that row19 caused model errors, is semantically incorrect, or originated from an external corpus."},
            "limitations": ["Full-string JSON parsing only; text may contain embedded/fenced JSON or other structured sections.",
                "Non-JSON text is not a schema failure when no JSON output contract is required.",
                "Counts concern this historical export only, not V2-V9 or checkpoint training inputs.",
                "No semantic quality, source provenance, family leakage, native Tamil quality or model accuracy measured."],
            "training_rows_changed": 0, "human_reviewed_rows": 0, "human_review_denominator": len(rows),
            "final_packets_accessed": False, "training_ready": False}


if __name__ == "__main__":
    report = audit(sys.argv[1])
    with Path(sys.argv[2]).open("x", encoding="utf-8") as output:
        json.dump(report, output, ensure_ascii=False, indent=2)
        output.write("\n")
    print(json.dumps({k: report[k] for k in ("row_count", "column_representation_counts", "training_rows_changed")}))
