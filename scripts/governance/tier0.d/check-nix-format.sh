#!/usr/bin/env bash
# Check changed Nix files with the formatter and exclusions from nix/treefmt.nix.
# Usage: check-nix-format.sh [--pre-commit | --files PATH...]
set -euo pipefail

if ! command -v alejandra >/dev/null; then
  echo "[tier0.d/check-nix-format] WARN: alejandra unavailable, skipping" >&2
  exit 0
fi

mode=${1:-}
if [[ $mode == --files ]]; then
  shift
  paths=("$@")
else
  cd "$(git rev-parse --show-toplevel)"
  range=(origin/main...HEAD)
  if [[ $mode == --pre-commit ]]; then
    range=(--cached)
  fi
  paths=()
  # Wait for Git explicitly so a failed diff cannot look like an empty one.
  exec {fd}< <(git diff --name-only -z --diff-filter=ACMRT "${range[@]}" -- '*.nix')
  diff_pid=$!
  mapfile -d '' -t paths <&"$fd"
  exec {fd}<&-
  wait "$diff_pid"
fi

files=()
for path in "${paths[@]}"; do
  path=${path#./}
  case "$path" in
    templates/*|archive/*) continue ;;
    nix/hosts/*/deploy-options.local.nix)
      host=${path#nix/hosts/}
      if [[ ${host%/*} != */* ]]; then
        continue
      fi
      ;;
  esac
  if [[ $path == *.nix ]]; then
    files+=("$path")
  fi
done

if (( ${#files[@]} == 0 )); then
  exit 0
fi
if [[ $mode == --pre-commit ]]; then
  for path in "${files[@]}"; do
    git cat-file blob ":$path" | alejandra --check
  done
else
  alejandra --check -- "${files[@]}"
fi
