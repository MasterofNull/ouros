#!/usr/bin/env bash
# Purpose: Tier-0 staged-diff and landing-text sterility & local-identity leak guard.
# Usage: check-sterility-leak-guard.sh [--pre-commit|--maintenance|--text-file PATH]
set -eu
exec python3 - "$@" <<'PYTHON'
import argparse
import os
from pathlib import Path
import re
import subprocess
import sys

owner = "hyper" + "d"
patterns = {
    "local_home_path": r"(?:(?<![A-Za-z0-9_.-])/(?:home|Users)/|[Cc]:\\Users\\)(?!(?:\$\{[^}]+\}|\$\w+|\{[^}]+\}|<[^>]+>|(?:alice|bob|example|aqosvm|user|ai-user)\.*)(?![\w.-]))[\w.-]+",
    "personal_username": rf"\b{owner}\b",
    "worktree_or_scratch_path": r"\.agents/delegation/" + r"worktrees/|/\.gemini/|/tmp/rv\.",
    "legacy_repo_path": "Documents/" + "NixOS-Dev-Quick-Deploy",
    "secret_or_key_material": (
        r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----|AGE-" + "SECRET-KEY-"
        r"|\bsk-(?!ssh-)[A-Za-z0-9_-]{16,}|(?<![A-Za-z0-9_-])(?:ghp_|github_pat_|gho_|ghs_|ghu_|ghr_|glpat-|(?:AKIA|ASIA)[0-9A-Z]{16}|xox[baprs]-)"  # sterility-ok
        r"|://[^/\s:@]*:(?!(?:\$\{\w+\}|\$\w+|\{\w+\}|<\w+>)@)[^/\s@]+@"  # sterility-ok
    ),
}
private = re.compile(r"\b(?:10\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01])|192\.168|100\.(?:6[4-9]|[7-9]\d|1[01]\d|12[0-7]))(?:\.\d{1,3}){2}\b")


def additions():
    root = os.environ.get("STERILITY_GUARD_ROOT", Path.cwd())
    marker = Path(root) / ".git"
    if not args.pre_commit and marker.is_file():
        pointer = marker.read_text().splitlines()
        if len(pointer) == 1 and pointer[0].startswith("gitdir: "):
            target = pointer[0][8:].strip()
            if target and not (marker.parent / target).exists():
                return
    diff = subprocess.check_output(
        ["git", "diff", "--cached", "-U0", "--diff-filter=AMCRT", "--no-renames", "--no-color",
         "--no-ext-diff", "--no-textconv", "--src-prefix=a/", "--dst-prefix=b/", "--no-relative"],
        cwd=root, stderr=subprocess.DEVNULL,
    )
    in_hunk = False
    path = None
    for line in diff.decode("utf-8", "replace").split("\n"):
        if line.startswith("diff --git "):
            in_hunk = False
            path = None
        elif not in_hunk and line.startswith("+++ "):
            path = line[4:].strip('"\t').removeprefix("b/")
            if (path.startswith(f"nix/hosts/{owner}/")
                    or path in {"LICENSE", "CREDITS.md"}
                    or (path.startswith("LICENSE.") and "/" not in path)):
                path = None
        elif line.startswith("@@ "):
            in_hunk = True
            number = int(line.split(" +")[1].split()[0].split(",")[0])
        elif in_hunk and path and line.startswith("+"):
            docs = path.startswith("docs/") or path.lower().endswith((".md", ".markdown", ".txt", ".rst", ".adoc"))
            yield path, number, line[1:], docs
            number += 1


parser = argparse.ArgumentParser()
parser.add_argument("--text-file", type=Path)
parser.add_argument("--pre-commit", action="store_true")
parser.add_argument("--pre-deploy", action="store_true")
parser.add_argument("--maintenance", action="store_true")
args = parser.parse_args()
failed = False
try:
    if args.text_file:
        lines = ((str(args.text_file), n, line, True)
                 for n, line in enumerate(args.text_file.read_text(errors="replace").splitlines(), 1))
    else:
        lines = additions()
    for path, number, line, docs in lines:
        if "sterility-ok" in line:
            continue
        for name, pattern in patterns.items():
            if name == "personal_username" and path == "config/package-count-baseline.json":
                continue
            if re.search(pattern, line):
                print(f"{path}:{number} {name}", file=sys.stderr)
                failed = True
        if docs and private.search(line):
            print(f"{path}:{number} private_lan_ip", file=sys.stderr)
            failed = True
except (OSError, subprocess.SubprocessError, ValueError, re.error) as error:
    print(f"sterility guard error: {error}", file=sys.stderr)
    sys.exit(1)
if failed:
    sys.exit(1)
print("[tier0.d/check-sterility-leak-guard] PASS")
PYTHON
