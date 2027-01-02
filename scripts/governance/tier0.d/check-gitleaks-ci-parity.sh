#!/usr/bin/env bash
# tier0.d/check-gitleaks-ci-parity.sh — run the exact CI secret-detection
# command (security.yml "Run Gitleaks") locally so tier0 cannot pass what CI blocks.
set -euo pipefail
REPO_ROOT="${GITLEAKS_PARITY_ROOT:-$(git rev-parse --show-toplevel 2>/dev/null || pwd)}"
cd "${REPO_ROOT}"

if ! command -v gitleaks >/dev/null 2>&1; then
  echo "[tier0.d/check-gitleaks-ci-parity] WARN: gitleaks not on PATH - CI parity not verified (reach it via aq-tool gitleaks)"
  exit 0
fi

source_dir=.
config=.gitleaks.toml
if [[ $(git rev-parse --is-inside-work-tree 2>/dev/null) == true ]]; then
    REPO_ROOT=$PWD
    snap_dir=$(mktemp -d)
    trap 'python3 -c "import shutil, sys; shutil.rmtree(sys.argv[1])" "$snap_dir"' EXIT
    python3 - "$snap_dir" <<'PY'
import os
import shutil
import subprocess
import sys
from pathlib import Path

snapshot = Path(sys.argv[1])
paths = subprocess.check_output(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"])
seen = set()
for entry in paths.split(b"\0"):
    if not entry or entry in seen:
        continue
    seen.add(entry)
    path = Path(os.fsdecode(entry))
    if path.is_symlink() or path.is_dir():
        continue
    target = snapshot / path
    target.parent.mkdir(parents=True, exist_ok=True)
    try:
        os.link(path, target)
    except FileNotFoundError:
        continue
    except OSError:
        shutil.copyfile(path, target)
PY
    source_dir=$snap_dir
    config="${REPO_ROOT}/.gitleaks.toml"
fi

if out="$(cd "$source_dir" && gitleaks detect --no-banner --redact --config "$config" --source . --no-git --exit-code 1 2>&1)"; then
  echo "[tier0.d/check-gitleaks-ci-parity] PASS: no gitleaks findings (CI-equivalent scan)"
  exit 0
fi
printf '%s\n' "${out}" | tail -40 >&2
echo "[tier0.d/check-gitleaks-ci-parity] FAIL: gitleaks findings; CI Secret Detection would block. Fix the value or allowlist in .gitleaks.toml" >&2
exit 1
