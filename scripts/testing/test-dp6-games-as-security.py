#!/usr/bin/env python3
"""Exercise DP6 catalog registration and offline arena validation."""

import json
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


class GamesAsSecurity(unittest.TestCase):
    def test_catalog(self) -> None:
        entries = json.loads((ROOT / "factory/packs/packs-catalog.json").read_text())["packs"]
        dp6 = [entry for entry in entries if entry["pack_id"] == "dp6-games-as-security"]
        self.assertEqual(len(dp6), 1)
        self.assertEqual(dp6[0]["status"], "planned")
        manifest = json.loads((ROOT / dp6[0]["manifest"]).read_text())
        self.assertEqual(manifest["status"], "planned")
        self.assertEqual(manifest["prerequisites"], dp6[0]["prerequisites"])

    def test_arena(self) -> None:
        valid = {
            "air_gapped": True,
            "egress_allowed": False,
            "external_targets": [],
            "deterministic_seed": 0,
            "netcode_fuzz_bounds": {"max_packet_bytes": 65535, "rate_limit_pps": 1},
        }
        cases = [
            ({}, ""),
            ({"air_gapped": 1}, "air_gapped"),
            ({"egress_allowed": True}, "egress_allowed"),
            ({"external_targets": ["outside"]}, "external_targets"),
            ({"deterministic_seed": None}, "deterministic_seed"),
            ({"netcode_fuzz_bounds": {}}, "max_packet_bytes"),
            ({"netcode_fuzz_bounds": {"max_packet_bytes": 65536, "rate_limit_pps": 1}}, "max_packet_bytes"),
            ({"netcode_fuzz_bounds": {"max_packet_bytes": 1, "rate_limit_pps": 0}}, "rate_limit_pps"),
        ]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "arena.json"
            for changes, field in cases:
                with self.subTest(changes=changes):
                    path.write_text(json.dumps({**valid, **changes}), encoding="utf-8")
                    result = subprocess.run(
                        ["scripts/security/ouros-arena-isolation-check", "--arena-config", str(path), "--json"],
                        cwd=ROOT, check=False, capture_output=True, text=True,
                    )
                    self.assertEqual(result.returncode, int(bool(field)), result.stderr)
                    report = json.loads(result.stdout)
                    self.assertIs(report["ok"], not field)
                    if field:
                        self.assertIn(field, " ".join(report["violations"]))
                    else:
                        self.assertEqual(report["violations"], [])


if __name__ == "__main__":
    unittest.main()
