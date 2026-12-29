#!/usr/bin/env python3
"""Exercise the registered DP5 pack and offline HTTP audit."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path


class Hardening(unittest.TestCase):
    def test_catalog(self) -> None:
        subprocess.run(["scripts/ai/aq-factory", "validate-pack", "--repo", "."], check=True)
        catalog = json.loads(Path("factory/packs/packs-catalog.json").read_text())
        self.assertIn("dp5-web-api-network-infra", [
            pack["pack_id"] for pack in catalog["packs"] if pack["status"] == "planned"
        ])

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
            for values, host, expected in cases:
                response.write_text(json.dumps(values))
                config.write_text(json.dumps(host if isinstance(host, dict) else {"host": host, "auth_enabled": False}))
                result = subprocess.run([
                    "scripts/security/ouros-web-api-hardening-check", "--headers-json",
                    response, "--config-json", config, "--json"
                ], check=False, capture_output=True, text=True)
                self.assertEqual(result.returncode, int(bool(expected)), result.stderr)
                self.assertIn(expected, " ".join(json.loads(result.stdout)["violations"]))


if __name__ == "__main__":
    unittest.main()
