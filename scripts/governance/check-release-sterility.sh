#!/usr/bin/env bash
# Check shipped files for personal identifiers and credential prefixes.
set -eu
root=$(dirname -- "$0")/../..
json=false
while (($#)); do
    case $1 in
        --target-dir) [[ -n ${2:-} ]] || exit 2
            root=$2
            shift ;;
        --json) json=true ;;
        *) exit 2 ;;
    esac
    shift
done
cd -- "$root" || exit 2
shopt -s nullglob
paths=()
for path in scripts/system/ouros* nix/modules/core/ouros-branding.nix \
    nix/iso/aqos-cosmic-iso.nix compose.ai-dev.yaml; do
    if [[ -f $path || -d $path ]]; then
        paths+=("$path")
    fi
done

if ((${#paths[@]} == 0)); then
    if $json; then
        echo '{"status":"FAIL","reason":"no release files matched"}'
    else
        echo "FAIL: no release files matched" >&2
    fi
    exit 1
fi
status=PASS
if (("${#paths[@]}")); then
    # Only count matches so credentials never appear in diagnostics.
    counts=$(rg --no-config --hidden --no-ignore --text --count --no-filename \
        -e '\b([s]k-|[g]hp_|[A]KIA)' \
        -- "${paths[@]}") || {
        [[ $? == 1 ]] || exit 2
    }
    if [[ -z $counts ]]; then
        # Keep matching lines inside the pipeline and propagate scan errors.
        matches=$(rg --no-config --hidden --no-ignore --text --no-filename \
            -e '\b[h]yperd\b|Documents/NixOS-Dev-Quick-Dep[l]oy' -- "${paths[@]}" |
            rg --no-config -v -c '# sterility-ok\b' -
            codes=("${PIPESTATUS[@]}")
            ((codes[0] <= 1 && codes[1] <= 1)) || exit 2
            exit 0
        ) || exit 2
        counts=$matches
    fi
    if [[ -n $counts ]]; then
        status=FAIL
    fi
fi
if $json; then
    printf '{"status":"%s"}\n' "$status"
else
    printf '%s\n' "$status"
fi
[[ $status == PASS ]]
