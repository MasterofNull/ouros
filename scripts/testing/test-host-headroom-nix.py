#!/usr/bin/env python3
"""Check store GC defaults and evaluated host memory limits."""

from pathlib import Path
import shutil
import subprocess
import unittest


class Headroom(unittest.TestCase):
    def test_defaults(self):
        source = Path("nix/modules/core/base.nix").read_text()
        for setting in (
            "min-free = lib.mkDefault 32212254720;",
            "max-free = lib.mkDefault 64424509440;",
            'dates = lib.mkDefault "daily";',
            'options = lib.mkDefault "--delete-older-than 5d";',
        ):
            self.assertIn(setting, source)

    @unittest.skipUnless(shutil.which("nix"), "nix unavailable")
    def test_host(self):
        subprocess.run([
            "nix", "eval", "--no-write-lock-file", "--json",
            ".#nixosConfigurations.hyperd-ai-dev.config",
            "--apply", """config:
              assert config.nix.gc.dates == [ "daily" ];
              let
                expected = {
                  qdrant = [ "1536M" "2G" ];
                  ai-litellm = [ "1G" "1536M" ];
                  command-center-dashboard-api = [ "1G" "1536M" ];
                  ai-aidb = [ "3G" "4G" ];
                  ai-hybrid-coordinator = [ "3G" "4G" ];
                };
                mib = value:
                  let parts = builtins.match "([0-9]+)([MG])" value;
                  in builtins.fromJSON (builtins.elemAt parts 0) *
                     (if builtins.elemAt parts 1 == "G" then 1024 else 1);
              in builtins.all (name:
                let limits = config.systemd.services.${name}.serviceConfig;
                in assert [ limits.MemoryHigh limits.MemoryMax ] == expected.${name};
                   assert mib limits.MemoryHigh < mib limits.MemoryMax;
                   true
              ) (builtins.attrNames expected)"""
        ], check=True)


if __name__ == "__main__":
    unittest.main()
