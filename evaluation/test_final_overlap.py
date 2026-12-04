"""Synthetic isolation checks; no actual final answers or training used."""
import json
import tempfile
import unittest
from pathlib import Path
from final_candidates.check_overlap import build_report, load_packets


class CandidateDiscoveryTests(unittest.TestCase):
    def packet(self, root, name, source="S1", evidence="Unique   EVIDENCE"):
        path = root / name
        path.write_text(json.dumps(dict(source_id=source, family="F1",
            evidence_packet={"en": evidence}, items=[dict(language="en", prompt="Synthetic prompt")])))
        return path

    def test_discovers_every_packet_and_ignores_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.packet(root, "first.json")
            self.packet(root, "additional.json")
            (root / "report.json").write_text('{"results": []}')
            self.assertEqual(len(load_packets(root, {"S1"})), 2)

    def test_rejects_unknown_source_and_empty_items(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = self.packet(root, "candidate.json", source="ORPHAN")
            with self.assertRaisesRegex(ValueError, "Unknown packet source"):
                load_packets(root, {"S1"})
            packet = json.loads(path.read_text()); packet.update(source_id="S1", items=[])
            path.write_text(json.dumps(packet))
            with self.assertRaisesRegex(ValueError, "items"):
                load_packets(root, {"S1"})

    def test_new_packet_probed_and_hashed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source_ids = ["FTSRC-MOSPI-ASUSE-2023-24", "FTSRC-RBI-PAYMENTS-2025-26",
                          "FTSRC-TRAI-INTERNET-MAR2025", "FTSRC-MSME-REVIEW-2024"]
            (root / "sources.json").write_text(json.dumps(dict(version="fixture", sources=[
                dict(source_id=x) for x in source_ids])))
            self.packet(root, "first.json", source_ids[0], evidence="Absent phrase")
            second = self.packet(root, "second.json", source_ids[2])
            export = root / "export.jsonl"
            export.write_text('{"prompt":"unique evidence", "completion":"fixture"}\n')
            report = build_report(export, root)
            self.assertEqual(report["packet_count"], 2)
            self.assertEqual(report["probes_with_matches"], 1)
            matches = [x for x in report["results"] if x["matched_rows"]]
            self.assertEqual(matches[0]["kind"], "second.json:full_evidence_en")
            self.assertEqual(matches[0]["matched_rows"][0]["export_line_1based"], 1)
            self.assertEqual({x["path"] for x in report["packets"]}, {"first.json", second.name})
            self.assertTrue(all(len(x["sha256"]) == 64 for x in report["packets"]))
            self.assertFalse(report["freeze_approved"])


if __name__ == "__main__":
    unittest.main()
