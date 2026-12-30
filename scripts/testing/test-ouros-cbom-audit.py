#!/usr/bin/env python3
"""Exercise CBOM classification and the deprecated algorithm gate."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class AuditTest(unittest.TestCase):
    def test_tokens(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            script = Path(__file__).resolve().parents[1] / "security/ouros-cbom-audit"
            command = [sys.executable, str(script), "--scan-dir", directory,
                       "--json", "--fail-on-deprecated"]
            (root / ".agents").mkdir()
            (root / ".agents/old.py").write_text("md5")
            for category, tokens in (
                ("quantum_vulnerable", "curve25519-sha256 curve25519 ssh-dss dsa secp256r1 secp256k1 prime256v1"),
                ("deprecated_broken", "3des-cbc 3des md5sum sha1sum"),
                ("pqc_ready", "sha2-256 sha2-512 hmac-sha2-512"),
            ):
                for token in tokens.split():
                    with self.subTest(token=token):
                        (root / "config.nix").write_text(f"KexAlgorithms {token}")
                        result = subprocess.run(command, capture_output=True, check=False)
                        report = json.loads(result.stdout)
                        self.assertEqual(report["algorithms"], {token: category})
                        self.assertEqual(result.returncode, 2 if category == "deprecated_broken" else 0)
                        self.assertEqual(report["files_scanned"], 1)

    def test_extensionless_script(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            (Path(directory) / "audit").write_text("#!/usr/bin/env bash\nmd5sum input\n")
            script = Path(__file__).resolve().parents[1] / "security/ouros-cbom-audit"
            result = subprocess.run(
                [sys.executable, str(script), "--scan-dir", directory,
                 "--json", "--fail-on-deprecated"], capture_output=True, check=False
            )
            report = json.loads(result.stdout)
            self.assertGreaterEqual(report["files_scanned"], 1)
            self.assertEqual(report["algorithms"]["md5sum"], "deprecated_broken")
            self.assertEqual(result.returncode, 2)

    def test_empty_directory(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            script = Path(__file__).resolve().parents[1] / "security/ouros-cbom-audit"
            result = subprocess.run(
                [sys.executable, str(script), "--scan-dir", directory, "--json"],
                capture_output=True, check=False
            )
            report = json.loads(result.stdout)
            self.assertEqual(report["files_scanned"], 0)
            self.assertEqual(report["status"], "fail")
            self.assertEqual(result.returncode, 2)

    def test_inventory(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            script = Path(__file__).resolve().parents[1] / "security/ouros-cbom-audit"
            command = [sys.executable, str(script), "--scan-dir", directory,
                       "--json", "--fail-on-deprecated"]
            (root / "config.nix").write_text(
                "ML-KEM SHA-256 mlkem768x25519-sha256 RSA Ed25519"
            )
            (root / "test_crypto.py").write_text("md5")
            (root / "target").mkdir()
            (root / "target/old.rs").write_text("des")
            subprocess.run(command, check=True, capture_output=True)
            (root / "legacy.yaml").write_text("ssh-rsa md5")
            result = subprocess.run(command, capture_output=True, check=False)
            self.assertEqual(result.returncode, 2)
            report = json.loads(result.stdout)
            self.assertEqual(report["status"], "fail")
            self.assertEqual(report["files_scanned"], 3)
            self.assertEqual(report["counts"], {
                "pqc_ready": 2, "hybrid": 1, "quantum_vulnerable": 2,
                "deprecated_broken": 3,
            })


if __name__ == "__main__":
    unittest.main()
