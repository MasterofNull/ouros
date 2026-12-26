#!/usr/bin/env bash
# tier0.d/check-no-hardcoded-identity.sh — Sterile-repo ratchet (Slice M0).
#
# Blocks hardcoded personal usernames (e.g. hyperd) in non-comment NixOS
# modules, public host templates, and the hardware-agnostic host generator.
# Full-line comments (# ...) and standalone Nix `example = "...";` docstrings
# are excluded; missing targets or unreadable files fail closed.
set -euo pipefail

REPO_ROOT="${REPO_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)}"

python3 - "$REPO_ROOT" <<'PY'
import re
import sys
from pathlib import Path

root = Path(sys.argv[1])
targets = [
    root / "nix" / "modules",
    root / "nix" / "hosts" / "_example",
    root / "nix" / "hosts" / "community",
    root / "scripts" / "deploy" / "ouros-host-init",
]
pattern = re.compile(r"\bhyperd\b", re.IGNORECASE)
standalone_example = re.compile(r'^\s*example\s*=\s*"[^"]*"\s*;\s*(?:#.*)?$')
violations: list[str] = []


def strip_unquoted_comment(line: str) -> str:
    in_quote = ""
    escaped = False
    for idx, ch in enumerate(line):
        if escaped:
            escaped = False
            continue
        if ch == "\\" and in_quote:
            escaped = True
            continue
        if ch in ('"', "'"):
            if not in_quote:
                in_quote = ch
            elif in_quote == ch:
                in_quote = ""
        elif ch == "#" and not in_quote:
            return line[:idx]
    return line


def scan_file(path: Path) -> None:
    try:
        lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
    except OSError as exc:
        print(f"[tier0.d/check-no-hardcoded-identity] FAIL: unreadable file {path}: {exc}", file=sys.stderr)
        sys.exit(1)
    rel = path.relative_to(root)
    for idx, line in enumerate(lines, 1):
        stripped = line.lstrip()
        if stripped.startswith("#"):
            continue
        if standalone_example.match(line):
            continue
        code_part = strip_unquoted_comment(line)
        if pattern.search(code_part):
            violations.append(f"{rel}:{idx}: {line.strip()}")


scanned = 0
for target in targets:
    if not target.exists():
        print(f"[tier0.d/check-no-hardcoded-identity] FAIL: required target missing: {target}", file=sys.stderr)
        sys.exit(1)
    if target.is_file():
        scan_file(target)
        scanned += 1
    elif target.is_dir():
        for p in sorted(target.rglob("*")):
            if p.is_file():
                scan_file(p)
                scanned += 1

if scanned == 0:
    print("[tier0.d/check-no-hardcoded-identity] FAIL: zero files scanned", file=sys.stderr)
    sys.exit(1)

if violations:
    print("[tier0.d/check-no-hardcoded-identity] FAIL: hardcoded personal identity found in sterile paths:", file=sys.stderr)
    for v in violations[:25]:
        print(f"  {v}", file=sys.stderr)
    sys.exit(1)

print(f"[tier0.d/check-no-hardcoded-identity] PASS: zero hardcoded personal identities across {scanned} files in nix/modules, public templates, and ouros-host-init")
PY
