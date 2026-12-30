"""Static checks for the standalone lite profile."""
from pathlib import Path
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[2]
PROFILE = ROOT / "nix/modules/profiles/lite.nix"


class LiteProfile(unittest.TestCase):
    def test_parse(self):
        subprocess.run(["nix-instantiate", "--parse", PROFILE],
                       stdout=subprocess.DEVNULL, check=True)

    def test_defaults(self):
        source = PROFILE.read_text()
        for option in (
            "mcpServers.enable", "mcpServers.postgres.enable",
            "services.postgresql.enable", "services.qdrant.enable",
            "autoUpdate.enable", "deployment.mainSync.enable",
            "deployment.ledgerSync.enable",
        ):
            self.assertIn(f"{option} = lib.mkDefault false;", source)
        for option in (
            "secrets.enable", "localhostIsolation.enable", "roles.aiStack.enable",
            "llamaCpp.enable", "leaseSigningAuthority.enable",
            "revocationEpochAuthority.enable", "networking.firewall.enable",
            "security.apparmor.enable",
        ):
            self.assertIn(f"{option} = lib.mkDefault true;", source)
        self.assertIn("switchboard.remoteUrl = lib.mkDefault null;", source)
        self.assertIn("cfg.hardware.systemRamGb <= 16", source)

    def test_runbook(self):
        guide = (ROOT / "docs/operations/OFFLINE-INSTALLER-RUNBOOK.md").read_text()
        for heading in (
            "ISO and USB preparation", "Local binary cache",
            "Offline installation and flake switch", "Post-boot verification",
            "Rollback",
        ):
            self.assertIn(f"## {heading}", guide.splitlines())


if __name__ == "__main__":
    unittest.main()
