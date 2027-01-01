# FIX-SCRIPT-HEADER-1

## Details

The receipt test began with imports immediately after the shebang.

## What

Added the module purpose on line 2.

## How

Both commands exited 0. The receipt test produced no output.

```console
$ scripts/governance/check-script-header-standards.sh --all
[script-header] PASS: header standards validated (1800 files checked).
```

```console
$ python3 scripts/testing/test-live-flush-atomic-receipt.py
```

## Why

The header check requires a purpose within the first eight lines.
