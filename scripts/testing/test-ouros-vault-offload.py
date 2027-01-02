#!/usr/bin/env python3
# Purpose: Exercise vault safety against disposable Git repositories.
# Usage: python3 scripts/testing/test-ouros-vault-offload.py
# Security: Synthetic credentials only.

from pathlib import Path
import time
import runpy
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
    fixture_lines = [
        "-----BEGIN RSA PRIVATE KEY-----\nBODY\n-----END RSA PRIVATE KEY-----",
        "POSTGRES_PASSWORD=hunter2", "MY_API_KEY=abc123",
        "AWS_SESSION_TOKEN=abc123", "apiKey: abc123",
        '{"Authorization": "Bearer abc123"}', "github_pat_11ABCDEF_xyz",
        "postgres://u:hunter2@host/db", "password=abc,def;ghi",
        "GITHUB_TOKEN=synthetic", '"access_token": "synthetic"',
        "client_secret=synthetic", "DB_PASSWORD=synthetic",
        "AWS_SECRET_ACCESS_KEY=synthetic", "Authorization: Bearer synthetic",
        "ghp_synthetic", "sk-synthetic", "AKIA1234567890123456",
    ]
    fixture_lines.extend([
        "`password`: SYNTHVAL",
        "SECRET_KEY=SYNTH", "STRIPE_SECRET_KEY=SYNTH", "X-API-Key: SYNTH",
        "api-key: SYNTH", "PGPASSWD=SYNTH", "passwd: SYNTH",
        '{"tokens": "SYNTH"}', '--password value', '--token SYNTH',
        '--api-key "SYNTH value"', 'password="SYNTH value"',
        'Authorization: rawvalue', 'Authorization: Other SYNTH value',
        r'{"Authorization": "SYNTH \"value\"", "ok": true}',
        "password=ab}cdSYNTH", "ASIA1234567890123456",
        *[f"gh{kind}_SYNTH" for kind in "ousr"],
        "redis://:synthpw@localhost:6379/0", "https://synthtoken@github.com/o/r",
        "postgres://u:pa/ss@host/db", "postgres://u:p@ssSYNTH@host/db",
        "-----BEGIN EC PRIVATE KEY-----\nSYNTH",
    ])
    scrub = runpy.run_path(str(CLI))["scrub"]
    mark = "OUROS_VAULT_SCRUBBED"
    for label in ("API key", "**Private Key**", "Secret Key", "Access Token",
                  "Client Secret", "Auth Token"):
        assert scrub(f"{label}: SYNTH") == mark, label
    for wrapper in "*~":
        line = wrapper * 20_000
        started = time.perf_counter()
        assert scrub(line) == line
        elapsed = time.perf_counter() - started
        assert elapsed < 5.0, elapsed
        print(f"20,000 {wrapper} characters in {elapsed:.6f}s")
    for line in ("https://localhost:3000/users/a@b.com", "bypass=true", "compass=north"):
        assert scrub(line) == line
    additional_samples = [
        "postgresql://app:Ab#9xSYNTH@db:5432/x", "postgres://u:SYN?TH@host/db",
        "SMTP_PASS=SYNTH", "DB_PASS=SYNTH", "export DB_PWD=SYNTH", "PASS=SYNTH", "PWD=SYNTH",
    ]
    for secret in fixture_lines + additional_samples:
        expected = mark
        if secret.startswith("export "):
            expected = "export " + mark
        elif "://" in secret:
            expected = secret.split("://")[0] + "://" + mark + "@" + secret.rsplit("@", 1)[1]
        elif secret.startswith("{"):
            expected = "{" + mark
        assert scrub(secret) == expected, secret
    source.write_text(source.read_text() + "\n" + "\n".join(fixture_lines))
    for value in [
        'password := "hunter2"', "password: str = 'hunter2'", '"password" => "hunter2"',
        'password = correct horse battery',
        "**password**: SYNTH1", "*password*: SYNTH1", "__password__: SYNTH1", "~~password~~: SYNTH1",
    ]:
        assert scrub(value + "\nkeep") == mark + "\nkeep"
    for value in ['{"secrets": ["alpha1", "bravo2"]}', '{"api_key": {"value": "zulu9"}}']:
        assert scrub(value) == "{" + mark
    for value in [
        '{"url":"https://example.com/x","n":"keep","email":"a@b.com"}',
        "https://unpkg.com/@types/node", "https://example.com/?email=a@b.com",
        'token_count: 5', 'total_tokens=5;', '"cache_read_input_tokens": 12,', 'max_tokens: 4096',
    ]:
        assert scrub(value) == value
    assert scrub("task-runner and disk-usage risk-based") == "task-runner and disk-usage risk-based"
    for value in [
        'config["password"]="hunter2"', "os.environ['API_KEY'] = 'abc'",
    ]:
        assert scrub(value + "\nkeep").endswith(mark + "\nkeep")
    for label in ("PGP PRIVATE KEY BLOCK", "RSA PRIVATE KEY"):
        assert scrub(f"-----BEGIN {label}-----\nBODY\n-----END {label}-----\nkeep") == mark + "\nkeep"
    assert scrub("Fixed the token: parser's bug\nkeep1\nkeep2") == "Fixed the " + mark + "\nkeep1\nkeep2"
    assert scrub("Secret: we don't store it\nkeep") == mark + "\nkeep"
    ambiguous = [
        "**Password:**\nSYNTHVAL", "__password:__\nSYNTHVAL",
        "password: ```\nSYNTHVAL\n```", "**Password:** \n\nSYNTHVAL",
        '{"password":\n"LEAK"}', 'password: !!str |\n  LEAK', 'password: &a |\n  LEAK',
        'password = (\n "LEAK"\n)', 'password: abc\n  LEAK', 'password=<<EOF\nLEAK\nEOF',
        '{"password"\n: "hunter2"}', '{"password"\n\n: "hunter2"}',
        '"password":\n "hunter2"', '"secrets": [\n "alpha"\n ]',
        'password: {\n"v":"hunter2"}', 'password:\n- hunter2',
        'password: |-\n  MIIBODY', 'password:\n\n  hunter2',
        'password: |2 # comment\n  hunter2', 'password: "line one\n  line two SECRET"',
        '--password \\\nhunter2', '--password \\\nmore \\\nhunter2',
    ]
    for value in ambiguous:
        try:
            scrub(value + "\nkeep")
        except ValueError as error:
            assert str(error) == "Ambiguous multiline secret shape on line 1; redact manually before offloading"
        else:
            raise AssertionError(value)
    value = "-----BEGIN " * 8000
    start = time.perf_counter()
    assert scrub(value) == value
    elapsed = time.perf_counter() - start
    assert elapsed < 5.0, elapsed
    print(f"88,000-byte PEM scan: {elapsed:.6f}s")
    value = "a" * 80000
    start = time.perf_counter()
    assert scrub(value) == value
    assert time.perf_counter() - start < 5.0
    cmd = [CLI, "offload", "--vault-dir", vault, "--source", source]
    original = source.read_text()
    for value in ambiguous:
        source.write_text(value)
        assert "Ambiguous multiline secret shape" in run(*cmd, "--redact", "--apply", fail=True)
        assert not list(vault.glob("*.zst"))
    source.write_text(original)
    assert "Secret detected" in run(*cmd, "--apply", fail=True)
    run(*cmd, "--redact")
    assert not list(vault.glob("*.zst"))
    run("git", "-C", vault, "add", ".")
    run("git", "-C", vault, "commit", "-m", "Initialize")
    leftover = vault / run(*cmd, "--redact").strip()
    leftover.write_bytes(b"partial")
    run(*cmd, "--redact", "--apply", fail=True)
    leftover.rename(root / "partial")
    hook = vault / ".git/hooks/pre-commit"
    hook.write_text("#!/bin/sh\nexit 1\n")
    hook.chmod(0o700)
    run(*cmd, "--redact", "--apply", fail=True)
    assert not run("git", "-C", vault, "status", "--porcelain")
    hook.write_text("#!/bin/sh\nexit 0\n")
    run(*cmd, "--redact", "--apply")
    result = run("zstd", "-dc", next(vault.glob("*.zst")))
    assert result.count("OUROS_VAULT_SCRUBBED") == 5 + len(fixture_lines), result
    assert result == scrub(source.read_text())
    for value in ("PEM_BODY", "BASIC_VALUE", "TOKEN_VALUE", "ESCAPED", "MULTI WORD"):
        assert value not in result
    run("git", "-C", vault, "remote", "set-url", "origin", root / "missing")
    run(CLI, "publish", "--vault-dir", vault, "--apply", fail=True)
    assert not run("git", "-C", vault, "status", "--porcelain")
    sub = vault / "sub"
    sub.mkdir()
    for action in ("publish", "offload"):
        assert "toplevel" in run(CLI, action, "--vault-dir", sub, "--source", source, "--apply", fail=True)
    run("git", "-C", vault, "branch", "ancestor", "HEAD^")
    run("git", "-C", vault, "worktree", "add", "-b", "future", root / "ahead")
    run("git", "-C", root / "ahead", "commit", "--allow-empty", "-m", "Unmerged")
    run("git", "-C", root / "ahead", "switch", "--detach")
    run("git", "-C", vault, "worktree", "add", "--detach", root / "merged", "ancestor")
    for name in ("clean", "dirty", "kept"):
        run("git", "-C", vault, "worktree", "add", "--detach", root / name)
    (root / "dirty/nested").mkdir()
    (root / "dirty/nested/file").touch()
    run("git", "-C", vault, "worktree", "add", "--detach", root / "selected")
    selected = [CLI, "gc-worktrees", "--repo", root / "selected/../selected"]
    assert str(root / "selected") not in run(*selected)

    (root / "kept/.keep").touch()
    gc = [CLI, "gc-worktrees", "--repo", vault]
    run(CLI, "gc-worktrees", "--repo", root, "--apply", fail=True)
    run(*gc)
    assert (root / "clean").exists()
    run(*gc, "--apply")
    assert not (root / "merged").exists()
    assert (root / "ahead").exists()
    assert not (root / "clean").exists()
    assert (root / "dirty").exists() and (root / "kept").exists()
    run("git", "-C", vault, "worktree", "add", "--detach", root / "selected")
    nested = root / "selected/nested"
    nested.mkdir()
    run(CLI, "gc-worktrees", "--repo", nested, "--apply")
    assert (root / "selected").exists()
print("PASS vault offload")
