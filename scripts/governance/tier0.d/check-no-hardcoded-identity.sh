#!/usr/bin/env bash
# tier0.d/check-no-hardcoded-identity.sh — Sterile-repo ratchet (Slice M0).
#
# Fail-closed check blocking any occurrence of legacy personal identities
# (hyperd) anywhere in nix/modules/, nix/hosts/_example/, nix/hosts/community/,
# or scripts/deploy/ouros-host-init (zero exemptions — comments, strings, and
# examples must all remain sterile). Missing/wrong-type targets or unreadable
# files fail closed.
set -euo pipefail

REPO_ROOT="${REPO_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)}"

python3 - "$REPO_ROOT" <<'PY'
import os
import re
import sys
from pathlib import Path

root = Path(sys.argv[1])
targets = [
    (root / "nix" / "modules", "dir"),
    (root / "nix" / "hosts" / "_example", "dir"),
    (root / "nix" / "hosts" / "community", "dir"),
    (root / "scripts" / "deploy" / "ouros-host-init", "file"),
]
pattern = re.compile(r"hyperd", re.IGNORECASE)
violations: list[str] = []


def _fail_walk(exc: OSError) -> None:
    print(f"[tier0.d/check-no-hardcoded-identity] FAIL: unreadable directory during walk: {exc}", file=sys.stderr)
    sys.exit(1)


def scan_file(path: Path) -> None:
    if path.is_symlink():
        print(f"[tier0.d/check-no-hardcoded-identity] FAIL: file symlink not permitted in sterile tree: {path}", file=sys.stderr)
        sys.exit(1)
    rel = path.relative_to(root)
    if pattern.search(str(rel)):
        violations.append(f"{rel}:0: filename contains legacy personal identity")
    try:
        raw = path.read_bytes()
    except OSError as exc:
        print(f"[tier0.d/check-no-hardcoded-identity] FAIL: unreadable file {path}: {exc}", file=sys.stderr)
        sys.exit(1)
    if b"\x00" in raw:
        print(f"[tier0.d/check-no-hardcoded-identity] FAIL: non-UTF-8 / NUL-byte file not permitted in sterile tree: {rel}", file=sys.stderr)
        sys.exit(1)
    try:
        lines = raw.decode("utf-8").splitlines()
    except UnicodeDecodeError as exc:
        print(f"[tier0.d/check-no-hardcoded-identity] FAIL: invalid UTF-8 encoding in sterile tree {rel}: {exc}", file=sys.stderr)
        sys.exit(1)
    for idx, line in enumerate(lines, 1):
        if pattern.search(line):
            violations.append(f"{rel}:{idx}: {line.strip()}")


scanned = 0
for target, kind in targets:
    if target.is_symlink():
        print(f"[tier0.d/check-no-hardcoded-identity] FAIL: target symlink not permitted: {target}", file=sys.stderr)
        sys.exit(1)
    if kind == "dir":
        if not target.is_dir():
            print(f"[tier0.d/check-no-hardcoded-identity] FAIL: required target directory missing: {target}", file=sys.stderr)
            sys.exit(1)
        for dirpath, dirnames, filenames in os.walk(target, onerror=_fail_walk, followlinks=False):
            dirnames.sort()
            for dname in dirnames:
                dpath = Path(dirpath) / dname
                if dpath.is_symlink():
                    print(f"[tier0.d/check-no-hardcoded-identity] FAIL: directory symlink not permitted in sterile tree: {dpath}", file=sys.stderr)
                    sys.exit(1)
                drel = dpath.relative_to(root)
                if pattern.search(str(drel)):
                    violations.append(f"{drel}:0: directory name contains legacy personal identity")
            for fname in sorted(filenames):
                fpath = Path(dirpath) / fname
                scan_file(fpath)
                scanned += 1
    else:
        if not target.is_file():
            print(f"[tier0.d/check-no-hardcoded-identity] FAIL: required target file missing: {target}", file=sys.stderr)
            sys.exit(1)
        scan_file(target)
        scanned += 1

if scanned == 0:
    print("[tier0.d/check-no-hardcoded-identity] FAIL: zero files scanned", file=sys.stderr)
    sys.exit(1)

if violations:
    print("[tier0.d/check-no-hardcoded-identity] FAIL: hardcoded personal identity found in sterile paths:", file=sys.stderr)
    for v in violations[:25]:
        print(f"  {v}", file=sys.stderr)
    sys.exit(1)

print(f"[tier0.d/check-no-hardcoded-identity] PASS: zero hardcoded personal identities across {scanned} sterile files")
PY
