"""Lexical final-candidate isolation check; never a semantic leakage clearance.

Run from repository root:
python evaluation/final_candidates/check_overlap.py EXPORT_JSONL OUTPUT_JSON
"""
import hashlib
import json
import re
import sys
import unicodedata
from pathlib import Path


def sha(data):
    return hashlib.sha256(data).hexdigest()


def normalize(text):
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", text).casefold()).strip()


def load_packets(root, source_ids):
    """Discover candidate schemas, reject orphan sources and malformed packets."""
    packets = []
    for path in sorted(root.glob("*.json")):
        packet = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(packet, dict) or "evidence_packet" not in packet:
            continue
        if packet.get("source_id") not in source_ids:
            raise ValueError(f"Unknown packet source: {path.name}")
        if not isinstance(packet["evidence_packet"], dict) or not packet["evidence_packet"]:
            raise ValueError(f"Empty or malformed evidence: {path.name}")
        if not isinstance(packet.get("items"), list) or not packet["items"]:
            raise ValueError(f"Empty or malformed items: {path.name}")
        packets.append((path, packet))
    if not packets:
        raise ValueError("No candidate packets found")
    return packets


def build_report(export, root):
    root = Path(root)
    registry_path = root / "sources.json"
    registry = json.loads(registry_path.read_text())
    source_ids = {source["source_id"] for source in registry["sources"]}
    if len(source_ids) != len(registry["sources"]):
        raise ValueError("Duplicate registry source IDs")
    packets = load_packets(root, source_ids)
    raw = Path(export).read_bytes()
    rows = [json.loads(line) for line in raw.decode().splitlines() if line.strip()]
    row_hashes = [sha(json.dumps(r, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()) for r in rows]
    texts = [normalize("\n".join(str(v) for v in r.values())) for r in rows]
    probes = []
    for source in registry["sources"]:
        for field in ("url", "landing_url", "publisher", "source_id"):
            if field in source:
                probes.append((source["source_id"], field, source[field]))
    # Authored distinctive lexical probes; these are not exhaustive aliases.
    phrases = {
        "FTSRC-MOSPI-ASUSE-2023-24": ["ASUSE", "unincorporated non-agricultural", "498024"],
        "FTSRC-RBI-PAYMENTS-2025-26": ["Table IX.1", "2416169", "2,416,169"],
        "FTSRC-TRAI-INTERNET-MAR2025": ["Table 1.41", "407.69", "561.42"],
        "FTSRC-MSME-REVIEW-2024": ["MSME-TEAM", "Udyam/UAP", "24.14 crore", "24.14 கோடி"],
    }
    for source_id, values in phrases.items():
        if source_id not in source_ids:
            raise ValueError("Distinctive-phrase source missing from registry: " + source_id)
        probes.extend((source_id, "distinctive_phrase", value) for value in values)
    for path, packet in packets:
        probes.extend((packet["source_id"], path.name + ":full_evidence_" + language, text) for language, text in packet["evidence_packet"].items())
        probes.extend((packet["source_id"], path.name + ":full_prompt_" + item["language"], item["prompt"]) for item in packet["items"])
    results = []
    for source_id, kind, value in probes:
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Empty or nontext probe")
        needle = normalize(value)
        hits = [dict(export_line_1based=i + 1, canonical_row_sha256=row_hashes[i]) for i, text in enumerate(texts) if needle in text]
        results.append(dict(source_id=source_id, kind=kind, probe=value, matched_rows=hits))
    report = dict(
        version="final-candidate-lexical-overlap-v2", checked_at="2026-12-04",
        dataset_id="b4514dcf-d90e-496b-9703-3b1a5482f631", row_count=len(rows),
        export_source="Recovered historical dataset_export.jsonl; not a fresh service download or proof of training-column identity",
        export_raw_sha256=sha(raw),
        export_canonical_content_sha256=sha(("\n".join(sorted(row_hashes)) + "\n").encode()),
        registry_sha256=sha(registry_path.read_bytes()),
        registry_version=registry.get("version"),
        packets=[dict(path=path.name, sha256=sha(path.read_bytes()),
                      source_id=packet["source_id"], family=packet.get("family"),
                      prompt_count=len(packet["items"])) for path, packet in packets],
        packet_count=len(packets),
        script_sha256=sha(Path(__file__).read_bytes()),
        method="NFKC normalization, casefold, collapse whitespace, then substring match across every exported field; exact normalized lexical match only",
        probe_count=len(probes), probes_with_matches=sum(bool(r["matched_rows"]) for r in results),
        results=results,
        freeze_approved=False, semantic_independence_established=False, human_reviewed_rows=0,
        limitations=[
            "No paraphrase, translation, numeric-reformatting, scenario-family or semantic overlap clearance.",
            "Publisher and acronym matches can be topical rather than leakage; zero lexical hits cannot establish independence.",
            "Only the recovered two-column export was checked; server-side training transformation remains unverified.",
            "Source reuse permission, source snapshots, independent content review and native Tamil review remain pending.",
            "No model predictions, accuracy measurement, training revision or model selection performed. Final candidates remain prohibited for training including paraphrases.",
        ],
    )
    return report


def main(export, output):
    report = build_report(export, Path(__file__).resolve().parent)
    Path(output).write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({k: report[k] for k in ("row_count", "probe_count", "probes_with_matches", "export_raw_sha256", "freeze_approved")}))


if __name__ == "__main__":
    main(*sys.argv[1:])
