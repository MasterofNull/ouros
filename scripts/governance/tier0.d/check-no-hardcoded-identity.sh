#!/usr/bin/env bash
# tier0.d/check-no-hardcoded-identity.sh — Sterile-repo ratchet (Slice M0).
#
# Blocks hardcoded personal usernames (e.g. hyperd) in non-comment NixOS
# modules, public host templates, and the hardware-agnostic host generator.
# Comments (# ...) and Nix `example =` docstrings are excluded.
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
violations: list[str] = []


def scan_file(path: Path) -> None:
    try:
        lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
    except OSError:
        return
    rel = path.relative_to(root)
    for idx, line in enumerate(lines, 1):
        stripped = line.lstrip()
        if stripped.startswith("#"):
            continue
        if stripped.startswith("example ="):
            continue
        code_part = line.split("#", 1)[0]
        if pattern.search(code_part):
            violations.append(f"{rel}:{idx}: {line.strip()}")


for target in targets:
    if target.is_file():
        scan_file(target)
    elif target.is_dir():
        for p in sorted(target.rglob("*")):
            if p.is_file():
                scan_file(p)

if violations:
    print("[tier0.d/check-no-hardcoded-identity] FAIL: hardcoded personal identity found in sterile paths:", file=sys.stderr)
    for v in violations[:25]:
        print(f"  {v}", file=sys.stderr)
    sys.exit(1)

print("[tier0.d/check-no-hardcoded-identity] PASS: zero hardcoded personal identities in nix/modules, public templates, and ouros-host-init")
PY
