#!/usr/bin/env python3
"""Exercise staged additions and landing text with synthetic leaks."""

import os
import runpy
import subprocess
import tempfile
from pathlib import Path
from types import SimpleNamespace

guard = Path(__file__).resolve().parents[1] / "governance/tier0.d/check-sterility-leak-guard.sh"
cases = {
    "local_home_path": "/home/" + "private/file",
    "worktree_or_scratch_path": ".agents/delegation/" + "worktrees/test",
    "legacy_repo_path": "Documents/" + "NixOS-Dev-Quick-Deploy",
    "private_lan_ip": "192.168." + "1.42",
    "secret_or_key_material": "-----BEGIN " + "PRIVATE KEY-----",
    "personal_username": "hyper" + "d",
}

with tempfile.TemporaryDirectory() as directory:
    root = Path(directory)
    subprocess.run(["git", "init", "-q"], cwd=root, check=True)
    host = root / "nix/hosts" / cases["personal_username"] / "default.nix"
    host.parent.mkdir(parents=True)
    host.write_text(cases["local_home_path"])
    baseline = root / "config/package-count-baseline.json"
    baseline.parent.mkdir()
    target = cases["personal_username"] + "-host"
    for kind in ("personal_username", "local_home_path", "secret_or_key_material",
                 "worktree_or_scratch_path", "legacy_repo_path"):
        key = target if kind == "personal_username" else target + " " + cases[kind]
        baseline.write_text(f'{{"{key}": 1}}\n')
        subprocess.run(["git", "add", "config"], cwd=root, check=True)
        result = subprocess.run([guard, "--pre-commit"], cwd=root, capture_output=True, text=True, check=False)
        if kind == "personal_username":
            assert result.returncode == 0, result
        else:
            assert result.returncode == 1 and f":1 {kind}" in result.stderr, result
    baseline.write_text(f'{{"{target}": 1}}\n')
    body = root / "body.md"
    clean = "scripts/ai/aq-land 127.0.0.1 192.0.2.1 dev-disk-by-uuid.swap disk-check\n"
    clean += cases["local_home_path"] + " sterility-ok\n"
    clean += "Pillow==10.4.0 /home/${USER}/x postgresql://{user}:{pw}@{host}/db\n"
    clean = clean.rstrip() + " ASIA pacific region sk-ssh-ed25519@openssh.com /home/user/project /home/ai-user/x /home/alice. redis://:${REDIS_PASSWORD}@localhost postgresql://${USER}:${PASS}@h redis://:$VAR@h redis://:{var}@h redis://:<VAR>@h\n"
    secrets = ["github_" + "pat_dummy", "AGE-" + "SECRET-KEY-dummy", "demo:" + "//name:dummy@host"]
    secrets.extend(["redis:" + "//:mysecretpw@localhost", "postgres:" + "//admin:s3cr3t@db.local",
                    "AKIA" + "A" * 16, "ASIA" + "B" * 16, "sk-" + "a" * 16])
    samples = list(cases.items()) + [("secret_or_key_material", value) for value in secrets]
    clean = clean.rstrip() + " nix/home/base.nix docs/home/guide.md\n"
    samples.extend([("local_home_path", "/home/" + "jdoe/project"),
                    ("local_home_path", "HOME=/home/" + "privateuser"),
                    ("secret_or_key_material", "redis:" + "//:hunter2@host")])
    for name, value in [("", ""), *samples]:
        body.write_text(clean + value)
        subprocess.run(["git", "add", "."], cwd=root, check=True)
        for args in (["--pre-commit"], ["--pre-deploy"], ["--maintenance"], ["--text-file", str(body)]):
            result = subprocess.run([guard, *args], env=dict(os.environ, STERILITY_GUARD_ROOT=directory),
                                    check=False, capture_output=True, text=True)
            assert result.returncode == int(bool(name)), result
            if name:
                assert result.stderr == f"{body if args[0] == "--text-file" else body.name}:4 {name}\n", result
                assert not result.stdout
    body.write_text(clean)
    subprocess.run(["git", "commit", "-qm", "base"], cwd=root, check=True,
                   env=dict(os.environ, GIT_AUTHOR_NAME="test", GIT_AUTHOR_EMAIL="test@example.org",
                            GIT_COMMITTER_NAME="test", GIT_COMMITTER_EMAIL="test@example.org"))
    subprocess.run(["git", "mv", "body.md", "renamed.md"], cwd=root, check=True)
    (root / "renamed.md").write_text(clean + "++ " + cases["local_home_path"])
    subprocess.run(["git", "add", "."], cwd=root, check=True)
    result = subprocess.run([guard], cwd=root, check=False, capture_output=True, text=True)
    assert result.returncode == 1 and result.stderr == "renamed.md:4 local_home_path\n", result
    module = runpy.run_path(str(guard.parents[2] / "ai/aq-land"))
    land = module["Land"].__new__(module["Land"])
    land.W = root
    land.dir = root
    notes = root / "my notes.md"
    notes.write_text("192.168.1.50")
    subprocess.run(["git", "add", notes.name], cwd=root, check=True)
    result = subprocess.run([guard], cwd=root, check=False, capture_output=True, text=True)
    assert "my notes.md:1 private_lan_ip" in result.stderr, result
    licenses = root / "LICENSES/notes.md"
    licenses.parent.mkdir()
    licenses.write_text(cases["local_home_path"])
    subprocess.run(["git", "add", "LICENSES/notes.md"], cwd=root, check=True)
    result = subprocess.run([guard], cwd=root, check=False, capture_output=True, text=True)
    assert "LICENSES/notes.md:1 local_home_path" in result.stderr, result

    body.write_text("## What\nFix rendering.\n")
    land.a = SimpleNamespace(body_file=str(body), author_lane="author")
    path = cases["local_home_path"] + "/body.md"
    land.attempt_failures = lambda: [{"stage": "pr", "kind": "Stop", "head_sha": "a" * 40, "detail": path + " " + cases["legacy_repo_path"]}]
    land.changes_since = lambda head: ["Fix " + cases["private_lan_ip"]]
    rendered = land.body({"notes": [cases["worktree_or_scratch_path"]], "disposition": "PASS",
                              "subject": "b" * 64, "head": "a" * 40, "reviewer": "reviewer", "run_id": "1", "lane": "test"})
    assert "<HOME>/file/body.md" in rendered and "<WORKTREE>" in rendered
    assert path not in rendered and cases["worktree_or_scratch_path"] not in rendered

    assert "<LEGACY-REPO>" in rendered and "<PRIVATE-IP>" in rendered
    assert land._sterilize_generated_line(cases["secret_or_key_material"]) == "[redacted generated detail]"

    commit = root / "commit.txt"
    land.a = SimpleNamespace(body_file=str(body), commit_msg_file=str(commit), title="Clean")
    for dirty in (body, commit):
        body.write_text(clean)
        commit.write_text(clean)
        dirty.write_text(cases["local_home_path"])
        try:
            land.local_ci_gates()
        except module["Stop"] as error:
            assert "exit 1" in str(error) and "local_home_path" in str(error), error
        else:
            raise AssertionError(f"leaking {dirty.name} accepted")
    commit.write_text(clean)
    land.a.title = cases["private_lan_ip"]
    try:
        land.local_ci_gates()
    except module["Stop"] as error:
        assert "title.txt:1 private_lan_ip" in str(error), error
    else:
        raise AssertionError("leaking title accepted")
print("PASS")
