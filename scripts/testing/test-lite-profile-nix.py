#!/usr/bin/env python3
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
            "secrets.enable", "localhostIsolation.enable",
            "llamaCpp.enable", "leaseSigningAuthority.enable",
            "revocationEpochAuthority.enable", "networking.firewall.enable",
            "security.apparmor.enable",
        ):
            self.assertIn(f"{option} = lib.mkDefault true;", source)
        self.assertIn("switchboard.remoteUrl = lib.mkDefault null;", source)
        self.assertIn("cfg.hardware.systemRamGb <= 16", source)

    def test_minimal_overlay(self):
        expression = """
          let
            pkgs = import <nixpkgs> {};
            inherit (pkgs) lib;
            result = lib.evalModules {
              specialArgs = { inherit pkgs; };
              modules = [
                ./nix/modules/profiles/minimal.nix
                ./nix/modules/profiles/lite.nix
                {
                  options.environment.systemPackages = lib.mkOption { type = lib.types.listOf lib.types.anything; };
                  options.services = lib.mkOption { type = lib.types.attrsOf lib.types.anything; };
                  options.security = lib.mkOption { type = lib.types.attrsOf lib.types.anything; };
                  options.networking = lib.mkOption { type = lib.types.attrsOf lib.types.anything; };
                  options.assertions = lib.mkOption { type = lib.types.listOf lib.types.anything; };
                  options.mySystem = {
                    profile = lib.mkOption { type = lib.types.str; };
                    hardware.systemRamGb = lib.mkOption { type = lib.types.int; default = 16; };
                    roles.aiStack.enable = lib.mkEnableOption "AI stack";
                    roles.desktop.enable = lib.mkEnableOption "desktop";
                    roles.gaming.enable = lib.mkEnableOption "gaming";
                    roles.server.enable = lib.mkEnableOption "server";
                    roles.virtualization.enable = lib.mkEnableOption "virtualization";
                  } // lib.genAttrs [
                    "aiStack" "secrets" "localhostIsolation" "autoUpdate"
                    "deployment" "mcpServers" "profileData"
                  ] (name: lib.mkOption { type = lib.types.attrsOf lib.types.anything; });
                  config.mySystem.profile = "minimal";
                }
              ];
            };
          in result.config.mySystem.roles.aiStack.enable
        """
        enabled = subprocess.check_output(
            ["nix", "eval", "--offline", "--impure", "--expr", expression],
            cwd=ROOT, text=True,
        )
        self.assertEqual(enabled.strip(), "true")

    def test_real_module(self):
        expression = """
          let
            host = (builtins.getFlake (toString ./.)).nixosConfigurations.hyperd-minimal;
            result = host.extendModules {
              modules = [
                ./nix/modules/profiles/lite.nix
                ({ lib, ... }: { mySystem.hardware.systemRamGb = lib.mkForce 16; })
              ];
            };
          in result.config.mySystem.aiStack.llamaCpp.enable
        """
        enabled = subprocess.check_output(
            ["nix", "eval", "--offline", "--impure", "--expr", expression],
            cwd=ROOT, text=True,
        )
        self.assertEqual(enabled.strip(), "true")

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
