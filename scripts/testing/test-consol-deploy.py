#!/usr/bin/env python3
"""Check deployment entry points without invoking deployment operations."""

from pathlib import Path
import runpy
from unittest.mock import patch


def main():
    deploy = Path(__file__).resolve().parents[1] / "deploy"
    cli = (deploy.parents[1] / "nix/modules/core/ouros-cli.nix").read_text()
    commands = {line.strip() for line in cli.splitlines()}
    for name in ("backup-verify", "hw-profile", "install-remote"):
        install = f"install -m 0755 ${{../../../scripts/deploy/ouros-{name}}} \"$out/bin/ouros-{name}\""
        assert install in commands, name
        assert f"ln -sf ouros-{name} \"$out/bin/aq-{name}\"" in commands, name
        assert f"ln -sf aq-{name} \"$out/bin/ouros-{name}\"" not in commands, name

    for name in ("backup-verify", "deploy", "hw-profile", "install-remote"):
        canonical = deploy / f"ouros-{name}"
        shim = deploy / f"aq-{name}"
        for script in (canonical, shim):
            assert script.is_file() and script.stat().st_mode & 0o111, script
            compile(script.read_bytes(), str(script), "exec")
        launch = runpy.run_path
        with patch("runpy.run_path") as delegate:
            launch(str(shim), run_name="__main__")
            delegate.assert_called_once_with(str(canonical), run_name="__main__")


if __name__ == "__main__":
    main()
