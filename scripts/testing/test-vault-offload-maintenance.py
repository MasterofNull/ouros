#!/usr/bin/env python3
"""Verify weekly vault maintenance and post-merge worktree cleanup."""
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory


root = Path(__file__).resolve().parents[2]
helper = root / "scripts/git/ouros-post-merge-gc"
module = root / "nix/modules/services/ouros-vault-maintenance.nix"


def run(*args):
    return subprocess.check_output(args, text=True).strip()


def main():
    run("nix-instantiate", "--parse", module)
    source = module.read_text()
    assert "options.mySystem.memoryVault.maintenance.enable" in source
    assert "./ouros-vault-maintenance.nix" in module.with_name("default.nix").read_text().split()
    assert "unitConfig.ConditionPathIsDirectory" in source
    assert "lib.mkEnableOption" in source
    assert "systemd.user.timers.ouros-vault-maintenance" in source
    assert 'OnCalendar = "weekly"' in source
    print("PASS Nix parse and weekly opt-in timer")

    with TemporaryDirectory() as temp:
        base = Path(temp).resolve()
        repo = base / "main"
        run("git", "init", "-q", repo)

        def git(*args):
            return run("git", "-C", repo, *args)

        git("-c", "user.name=Test", "-c", "user.email=test@example.invalid",
            "commit", "--allow-empty", "-qm", "base")
        names = ["self", "dirty", "kept", "locked", "unmerged", "clean"]
        for name in names:
            git("worktree", "add", "-q", "--detach", base / name)
        (base / "dirty/file").touch()
        (base / "kept/.keep").touch()
        git("worktree", "lock", base / "locked")
        run("git", "-C", base / "unmerged", "-c", "user.name=Test",
            "-c", "user.email=test@example.invalid", "commit", "--allow-empty", "-qm", "extra")
        missing = base / "missing"
        git("worktree", "add", "-q", "--detach", missing)
        missing.rename(base / "moved")
        assert "prunable" in git("worktree", "list", "--porcelain")
        command = [helper, "--repo", base / "self"]
        assert run(*command) == f"would remove {base / 'clean'}"
        assert all((base / name).exists() for name in names)
        print("PASS dry-run skips prunable missing worktree and preserves existing worktrees")
        assert run(*command, "--apply") == f"removed {base / 'clean'}"
        assert not (base / "clean").exists()
        assert all((base / name).exists() for name in names[:-1])
        assert repo.exists()
        print("PASS apply removes only clean merged detached worktree")


if __name__ == "__main__":
    main()
