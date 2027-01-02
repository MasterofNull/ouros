#!/usr/bin/env python3
"""Verify weekly vault maintenance and post-merge worktree cleanup."""
from pathlib import Path
import os
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory


root = Path(__file__).resolve().parents[2]
helper = root / "scripts/ai/ouros-post-merge-gc"
module = root / "nix/modules/services/ouros-vault-maintenance.nix"


def run(*args):
    return subprocess.check_output(args, text=True).strip()


def main():
    local_vars = subprocess.check_output(
        ["git", "rev-parse", "--local-env-vars"], text=True
    ).splitlines()
    for name in [*local_vars, "GIT_DIR", "GIT_INDEX_FILE", "GIT_WORK_TREE"]:
        os.environ.pop(name, None)

    run("nix-instantiate", "--parse", module)
    source = module.read_text()
    match = re.search(r"[$][{]([^{}]+/ouros-post-merge-gc)[}]", source)
    assert match, "Missing GC helper path"
    rel_path = Path(match.group(1))
    assert not rel_path.is_absolute()
    resolved = (module.parent / rel_path).resolve()
    assert resolved.is_file() and os.access(resolved, os.X_OK), resolved
    assert "options.mySystem.memoryVault.maintenance.enable" in source
    assert "./ouros-vault-maintenance.nix" in module.with_name("default.nix").read_text().split()
    assert "unitConfig.ConditionPathIsDirectory" in source
    assert "options.mySystem.memoryVault.maintenance.apply" in source
    assert 'maintenance.apply " --apply"' in source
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
        git("branch", "-M", "main")
        git("branch", "master")
        git("branch", "delegate/merged")
        git("worktree", "add", "-qb", "delegate/active", base / "active")
        names = ["self", "dirty", "kept", "locked", "unmerged", "clean"]
        for name in names:
            git("worktree", "add", "-q", "--detach", base / name)
        (base / "dirty/file").touch()
        (base / "kept/.keep").touch()
        git("worktree", "lock", base / "self")
        git("worktree", "lock", base / "locked")
        run("git", "-C", base / "unmerged", "-c", "user.name=Test",
            "-c", "user.email=test@example.invalid", "commit", "--allow-empty", "-qm", "extra")
        git("branch", "delegate/unmerged", run("git", "-C", base / "unmerged", "rev-parse", "HEAD"))
        missing = base / "missing"
        git("worktree", "add", "-q", "--detach", missing)
        missing.rename(base / "moved")
        assert "prunable" in git("worktree", "list", "--porcelain")
        command = [helper, "--repo", repo]
        installed = repo / "scripts/ai" / helper.name
        installed.parent.mkdir(parents=True)
        shutil.copy2(helper, installed)
        hook = root / ".githooks/post-merge"
        for mode in ("", "1"):
            subprocess.run(["bash", "-c", 'trap "wait" EXIT; source "$1"', "bash", hook],
                           cwd=repo, env=dict(os.environ, OUROS_POST_MERGE_GC_APPLY=mode), check=True)
            assert (base / "clean").exists() == (mode == "")
            assert ("delegate/merged" in git("branch")) == (mode == "")
            if not mode:
                assert run(*command).splitlines() == [
                    "would remove delegate/merged", f"would remove {base / 'clean'}"]
                assert all((base / name).exists() for name in names)
                print("PASS hook preview preserves merged branch and worktrees")
        assert set(git("branch", "--format=%(refname:short)").splitlines()) == {
            "main", "master", "delegate/active", "delegate/unmerged"}
        assert (base / "active").exists()
        assert "prunable" in git("worktree", "list", "--porcelain")
        print("PASS hook apply preserves active and unmerged branches, main, master and prunable records")
        assert run(*command, "--apply") == ""
        assert not (base / "clean").exists()
        assert all((base / name).exists() for name in names[:-1])
        assert repo.exists()
        print("PASS apply removes only clean merged detached worktree")


if __name__ == "__main__":
    main()
