#!/usr/bin/env bash
# Tier 0 public surface documentation guard.
set -euo pipefail

mode=warn
staged=false
explicit=false
files=()
while (($#)); do
    case "$1" in
        --mode) mode=${2:?missing mode}; shift ;;
        --staged|--pre-commit) staged=true ;;
        --pre-deploy) deploy=true ;;
        --maintenance|--all) ;;
        --files)
            explicit=true
            shift
            while (($#)) && [[ $1 != --* ]]; do
                files+=("$1")
                shift
            done
            continue ;;
        *) echo "Unknown argument: $1" >&2; exit 2 ;;
    esac
    shift
done
[[ $mode == warn || $mode == enforce ]] || { echo "Expected warn or enforce" >&2; exit 2; }

diff=(git diff --no-relative --no-renames --no-ext-diff)
if ! $explicit; then
    if [[ ${deploy:-false} == true ]]; then
        diff+=(HEAD)
    elif $staged || ! git diff --cached --quiet; then
        diff+=(--cached)
    fi
    # Preserve embedded newlines and propagate git errors.
    changes=$("${diff[@]}" --name-only -z --diff-filter=AM | base64 -w0)
    mapfile -d '' -t files < <(base64 -d <<< "$changes")
fi

surface=()
for path in "${files[@]}"; do
    path=${path#./}
    case "$path" in
        .agent/collaboration/PULSE.log|.agent/collaboration/RESUME.json|.agent/collaboration/HANDOFF.md) continue ;;
        docs/*|README.md|.agent/*|scripts/ai/aq-help-center) exit 0 ;;
    esac
    if [[ $path =~ ^scripts/(system|ai)/ouros-[^/]*$ ||
          $path == nix/modules/core/options.nix ||
          $path =~ ^dashboard/backend/api/routes/[^/]+\.py$ ]]; then
        surface+=("$path")
    fi
done
(("${#surface[@]}")) || exit 0

marker='# doc-drift-ok'
if [[ ${DOC_DRIFT_COMMIT_MESSAGE:-} == *"$marker"* ]]; then exit 0; fi
if $explicit; then
    for path in "${surface[@]}"; do
        if [[ -f $path ]] && grep -Fq "$marker" -- "$path"; then exit 0; fi
    done
else
    export GIT_LITERAL_PATHSPECS=1
    added=$("${diff[@]}" --no-color --unified=0 -- "${surface[@]}")
    if grep -Eq '^\+.*# doc-drift-ok' <<< "$added"; then exit 0; fi
fi

level=WARN
if [[ $mode == enforce ]]; then level=FAIL; fi
echo "$level: DOC-DRIFT-1: undocumented public surfaces. Update docs, evidence or help center, or add $marker." >&2
printf '  %s\n' "${surface[@]}" >&2
[[ $mode == warn ]]
