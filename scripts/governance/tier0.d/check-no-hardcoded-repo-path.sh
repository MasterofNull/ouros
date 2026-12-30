#!/usr/bin/env bash
# Purpose: Tier-0 ratchet blocking new hardcoded legacy repository paths in nix/ and scripts/.
# Usage: check-no-hardcoded-repo-path.sh [--pre-commit|--ci|--pre-deploy|--maintenance]
set -euo pipefail

cd "${REPO_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)}"
MODE="${1:---pre-commit}"

legacy="Documents/"
legacy+="NixOS-Dev-Quick-Deploy"

if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
    # The dashboard links its scripts directory into the store.
    if rg --hidden --no-ignore --follow -n -F "$legacy" \
        -g '!**/{tests,testing,docs,archive,archives}/**' -g '!test[-_]*' -g '!*.md' \
        -g '!scripts/governance/tier0.d/check-no-hardcoded-repo-path.sh' scripts/ nix/ >&2; then
        exit 1
    else
        status=$?
        if [[ $status != 1 ]]; then exit "$status"; fi
    fi
    echo "[tier0.d/no-hardcoded-repo-path] PASS"
    exit 0
fi

diff_args=()
if [[ "${TIER0_CI:-0}" == "1" || "${MODE}" != "--pre-commit" ]]; then
    if git rev-parse --verify --quiet origin/main >/dev/null 2>&1; then
        diff_args+=("origin/main...HEAD")
    elif git rev-parse --verify --quiet HEAD~1 >/dev/null 2>&1; then
        diff_args+=("HEAD~1..HEAD")
    else
        diff_args+=("--cached")
    fi
else
    diff_args+=("--cached")
fi

git diff "${diff_args[@]}" --no-ext-diff --no-textconv --no-renames -U0 -- nix/ scripts/ \
    ':(exclude,glob)**/tests/**' ':(exclude,glob)**/testing/**' ':(exclude,glob)**/docs/**' ':(exclude,glob)**/archive/**' ':(exclude,glob)**/archives/**' \
    ':(exclude,glob)**/test[-_]*' ':(exclude,glob)**/*.md' \
    ':(exclude)scripts/governance/tier0.d/check-no-hardcoded-repo-path.sh' |
    awk -v legacy="$legacy" '/^diff --git / {file=$0}
         /^@@ / {hunk=1}
         /^diff --git / {hunk=0}
         hunk && /^\+/ && index($0,legacy) {
             print file ": " $0 > "/dev/stderr"
             failed=1
         }
         END {exit failed}'

echo "[tier0.d/no-hardcoded-repo-path] PASS"
