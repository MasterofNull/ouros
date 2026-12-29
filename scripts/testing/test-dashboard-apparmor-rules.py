#!/usr/bin/env python3
"""Check the dashboard AppArmor profile without loading host policy."""

from pathlib import Path


def main() -> None:
    module = Path(__file__).resolve().parents[2] / "nix/modules/services/mcp-servers.nix"
    profile = module.read_text(encoding="utf-8").split(
        "profile command-center-dashboard-api flags=(attach_disconnected) {", 1
    )[1].split("\n          }", 1)[0]
    rules = [line.split("#", 1)[0].strip() for line in profile.splitlines()]
    for expected in (
        "/ r,",
        "/sys/class/power_supply/ r,",
        "/etc/aq-activation/deployment-id r,",
        "/nix/store/*-coreutils-full-*/bin/coreutils rix,",
    ):
        if rules.count(expected) != 1:
            raise SystemExit(f"Expected exactly one dashboard rule for {expected}")
    binary = "/nix/store/*-coreutils-full-*/bin/coreutils"
    if [rule for rule in rules if rule.startswith(binary)] != [f"{binary} rix,"]:
        raise SystemExit("Coreutils must inherit the dashboard profile")


if __name__ == "__main__":
    main()
