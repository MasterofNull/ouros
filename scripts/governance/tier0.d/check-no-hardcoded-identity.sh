#!/usr/bin/env bash
# tier0.d/check-no-hardcoded-identity.sh — Sterile-repo ratchet (Slice M0).
#
# Blocks hardcoded personal usernames (e.g. hyperd) in non-comment NixOS
# modules, public host templates, and the hardware-agnostic host generator.
# Uses Python's stdlib tokenize for Python files (so docstrings/strings with
# leading '#' are scanned) and skips full-line '#' comments / standalone Nix
# `example = "...";` docstrings. Missing/wrong-type targets or unreadable
# files fail closed.
set -euo pipefail

REPO_ROOT="${REPO_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)}"

python3 - "$REPO_ROOT" <<'PY'
import io
import re
import sys
import tokenize
from pathlib import Path

root = Path(sys.argv[1])
targets = [
    (root / "nix" / "modules", "dir"),
    (root / "nix" / "hosts" / "_example", "dir"),
    (root / "nix" / "hosts" / "community", "dir"),
    (root / "scripts" / "deploy" / "ouros-host-init", "file"),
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


def is_python_file(path: Path, text: str) -> bool:
    if path.suffix == ".py":
        return True
    first = text.splitlines()[0] if text else ""
    return first.startswith("#!") and "python" in first


def scan_file(path: Path) -> None:
    try:
        text = path.read_text(encoding="utf-8", errors="ignore")
    except OSError as exc:
        print(f"[tier0.d/check-no-hardcoded-identity] FAIL: unreadable file {path}: {exc}", file=sys.stderr)
        sys.exit(1)
    rel = path.relative_to(root)

    if is_python_file(path, text):
        try:
            for tok in tokenize.generate_tokens(io.StringIO(text).readline):
                if tok.type == tokenize.COMMENT:
                    continue
                if pattern.search(tok.string):
                    start_line = tok.start[0]
                    for offset, seg in enumerate(tok.string.splitlines()):
                        if pattern.search(seg):
                            violations.append(f"{rel}:{start_line + offset}: {seg.strip()}")
            return
        except tokenize.TokenError as exc:
            print(f"[tier0.d/check-no-hardcoded-identity] FAIL: invalid Python syntax in {rel}: {exc}", file=sys.stderr)
            sys.exit(1)

    is_nix = path.suffix == ".nix"
    for idx, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith("#"):
            continue
        if is_nix and standalone_example.match(line):
            continue
        code_part = strip_unquoted_comment(line)
        if pattern.search(code_part):
            violations.append(f"{rel}:{idx}: {line.strip()}")


scanned = 0
for target, kind in targets:
    if kind == "dir":
        if not target.is_dir():
            print(f"[tier0.d/check-no-hardcoded-identity] FAIL: required target directory missing: {target}", file=sys.stderr)
            sys.exit(1)
        for p in sorted(target.rglob("*")):
            if p.is_file():
                scan_file(p)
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

print(f"[tier0.d/check-no-hardcoded-identity] PASS: zero hardcoded personal identities across {scanned} files in nix/modules, public templates, and ouros-host-init")
PY
