#!/usr/bin/env python3
# Purpose: Exercise vault safety against disposable Git repositories.
# Usage: python3 scripts/testing/test-ouros-vault-offload.py
# Security: Synthetic credentials only.

from pathlib import Path
import subprocess
import tempfile

CLI = Path(__file__).resolve().parents[1] / "ai/ouros-vault-offload"


def run(*args, fail=False):
    result = subprocess.run(args, capture_output=True, text=True)
    assert bool(result.returncode) == fail, result.stderr
    return result.stderr if fail else result.stdout


with tempfile.TemporaryDirectory() as directory:
    root = Path(directory)
    vault = root / "vault"
    run("git", "init", "--bare", root / "remote")
    run("git", "clone", root / "remote", vault)
    for key in ("name", "email"):
        run("git", "-C", vault, "config", "user." + key, "test@example.invalid")
    for _ in range(2):
        run(CLI, "init", "--vault-dir", vault, "--apply")
    source = root / "input"
    source.write_text(r'''{"private_key":"-----BEGIN PRIVATE KEY-----\nPEM_BODY\n-----END PRIVATE KEY-----"}
Authorization: Basic BASIC_VALUE
authorization: Token TOKEN_VALUE
\"password\": \"ESCAPED VALUE\"
"password": "MULTI WORD VALUE"''')
    cmd = [CLI, "offload", "--vault-dir", vault, "--source", source]
    assert "Secret detected" in run(*cmd, "--apply", fail=True)
    run(*cmd, "--redact")
    assert not list(vault.glob("*.zst"))
    run(*cmd, "--redact", "--apply")
    result = run("zstd", "-dc", next(vault.glob("*.zst")))
    assert result.count("OUROS_VAULT_SCRUBBED") == 5, result
    for value in ("PEM_BODY", "BASIC_VALUE", "TOKEN_VALUE", "ESCAPED", "MULTI WORD"):
        assert value not in result
    sub = vault / "sub"
    sub.mkdir()
    for action in ("publish", "offload"):
        assert "toplevel" in run(CLI, action, "--vault-dir", sub, "--source", source, "--apply", fail=True)
    for name in ("clean", "dirty", "kept"):
        run("git", "-C", vault, "worktree", "add", "--detach", root / name)
    (root / "dirty/file").touch()
    (root / "kept/.keep").touch()
    gc = [CLI, "gc-worktrees", "--repo", vault]
    run(*gc)
    assert (root / "clean").exists()
    run(*gc, "--apply")
    assert not (root / "clean").exists()
    assert (root / "dirty").exists() and (root / "kept").exists()
print("PASS vault offload")
