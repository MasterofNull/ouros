#!/usr/bin/env python3
"""Exercise the registered DP5 pack and offline HTTP audit."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


class Hardening(unittest.TestCase):
    def test_catalog(self) -> None:
        entries = json.loads((ROOT / "factory/packs/packs-catalog.json").read_text())["packs"]
        matches = [entry for entry in entries if entry["pack_id"] == "dp5-web-api-network-infra"]
        self.assertEqual(len(matches), 1)
        entry = matches[0]
        self.assertEqual(entry["status"], "planned")
        self.assertEqual(entry["manifest"], "factory/packs/dp5-web-api-network-infra.json")
        manifest = json.loads((ROOT / entry["manifest"]).read_text())
        contract = json.loads((ROOT / "contracts/factory-domain-pack-v1.json").read_text())
        self.assertFalse(set(contract["required"]) - manifest.keys())
        if not contract["additionalProperties"]:
            self.assertFalse(manifest.keys() - contract["properties"].keys())
        self.assertEqual(manifest["pack_id"], entry["pack_id"])
        self.assertEqual(manifest["status"], "planned")
        self.assertEqual(manifest["prerequisites"], entry["prerequisites"])
        for path in [manifest["entry_manifest"], manifest["parity_test"], *manifest["layers"]]:
            target = (ROOT / path).resolve()
            self.assertTrue(target.is_relative_to(ROOT) and target.is_file(), path)

    def test_audit(self) -> None:
        headers = {
            "Content-Security-Policy": "default-src 'self'",
            "X-Content-Type-Options": "nosniff",
            "X-Frame-Options": "DENY",
            "Referrer-Policy": "no-referrer",
        }
        cases = [
            (headers, "127.0.0.1", ""),
            (headers, {"listen": "127.0.0.1:8080"}, ""),
            (headers, {"listen": "[::1]:8080"}, ""),
            ({}, "::1", "Content-Security-Policy"),
            ({}, "::1", "nosniff"),
            (dict(headers, **{"Access-Control-Allow-Origin": "*",
                              "Access-Control-Allow-Credentials": "true"}), "::1", "CORS"),
            (headers, {"server": {"host": "0.0.0.0"}}, "without auth"),  # noqa: S104
            (headers, {"HOST": "0.0.0.0"}, "without auth"),  # noqa: S104
            (headers, "::", "without auth"),
        ]
        with tempfile.TemporaryDirectory() as directory:
            response = Path(directory) / "headers"
            config = Path(directory) / "config"
            cases.extend([
                (headers, {"listenAddress": "0.0.0.0"}, "without auth"),  # noqa: S104
                (headers, {"bindAddress": "0.0.0.0"}, "without auth"),  # noqa: S104
                (headers, '{"host":"0.0.0.0","host":"127.0.0.1"}', "duplicate JSON key"),
            ])
            for values, host, expected in cases:
                response.write_text(json.dumps(values))
                if expected == "duplicate JSON key":
                    config.write_text(host)
                else:
                    config.write_text(json.dumps(host if isinstance(host, dict) else {"host": host, "auth_enabled": False}))
                result = subprocess.run([
                    str(ROOT / "scripts/security/ouros-web-api-hardening-check"), "--headers-json",
                    response, "--config-json", config, "--json"
                ], check=False, capture_output=True, text=True)
                self.assertEqual(result.returncode, int(bool(expected)), result.stderr)
                self.assertIn(expected, " ".join(json.loads(result.stdout)["violations"]))


if __name__ == "__main__":
    unittest.main()
