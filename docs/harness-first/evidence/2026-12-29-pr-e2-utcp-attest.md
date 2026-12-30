# E2 UTCP and release attestation

## Objective

Publish the UTCP manual and verify four artifact hashes and CycloneDX 1.5 output.

## Workflow/Session IDs

E2 R2 · codex-20261229-180218-senutg

## Delegation Decision

Bounded implementation and validation.

## Commands Executed

```sh
python3 -m unittest scripts/testing/test-ouros-utcp.py
python3 -m unittest scripts/testing/test-ouros-release-attest.py
nix-instantiate --parse nix/modules/core/ouros-cli.nix >/dev/null
bash -n scripts/system/ouros
python3 scripts/governance/check-python-types.py --staged
bash scripts/governance/check-script-header-standards.sh --changed --base HEAD --head "$(git write-tree)"
bash scripts/governance/tier0.d/check-active-wiring.sh
bash scripts/governance/tier0.d/check-sterility-leak-guard.sh --pre-commit
git diff --cached --check
ruff check dashboard/backend/api/routes/utcp.py scripts/system/ouros-utcp-export scripts/system/ouros-release-attest scripts/testing/test-ouros-utcp.py scripts/testing/test-ouros-release-attest.py
basedpyright dashboard/backend/api/routes/utcp.py scripts/system/ouros-utcp-export scripts/system/ouros-release-attest scripts/testing/test-ouros-utcp.py scripts/testing/test-ouros-release-attest.py
python3 -m py_compile dashboard/backend/api/routes/utcp.py scripts/system/ouros-utcp-export scripts/system/ouros-release-attest scripts/testing/test-ouros-utcp.py scripts/testing/test-ouros-release-attest.py
```

## Validation Evidence

R4 output with path-bearing startup and Git warnings omitted.

`python3 scripts/testing/test-ouros-utcp.py`

```text
UTCP exporter and dashboard passed
2026-12-29 19:26:45,640 - httpx2 - INFO - HTTP Request: GET http://testserver/.well-known/utcp.json "HTTP/1.1 200 OK"
..
----------------------------------------------------------------------
Ran 2 tests in 4.904s

OK
```

`python3 scripts/testing/test-ouros-release-attest.py`

```text
..
----------------------------------------------------------------------
Ran 2 tests in 1.030s

OK
```

`python3 scripts/testing/test-ouros-grade-m4.py`

```text
.............
----------------------------------------------------------------------
Ran 13 tests in 49.947s

OK
```

`nix fmt -- --fail-on-change nix/modules/core/ouros-cli.nix`

```text
traversed 1 files
emitted 1 files for processing
formatted 0 files (0 changed) in 2ms
```

`Parsed installPhase`

```text
installPhase EOF and shebang indentation passed
```

```text
PASS: python type/lint gate, 4 files, {'basedpyright': 1, 'ruff': 17} within baseline
```

```text
[script-header] PASS: header standards validated (2 files checked).
```

```text
PASS [active-wiring]: 2 target(s) checked, all wired into active callers.
```

```text
[tier0.d/check-sterility-leak-guard] PASS
```

```text
All checks passed!
```

```text
0 errors, 0 warnings, 0 notes
```

## Rollback Plan

Revert the integrated E2 change.

## Residual Risk

The installed CLI layout was tested with copied scripts. The Nix package was parsed only.

## Hint Feedback

Use the repository artifact list and guard parent traversal with slicing.


### R3 Review Fix Verification (`f39b2b3d7`)
- **Fails without fix**: `nix/modules/core/ouros-cli.nix` omitted `$out/dashboard/backend/api/routes/utcp.py` and Python wrappers; direct execution of a non-executable grade fixture failed bundle creation.
- **Passes with fix**: Installed `utcp.py` into `$out` and wrapped both `ouros-utcp-export` and `ouros-release-attest` with `${pkgs.python3}/bin/python3`; removed untrusted `Path.cwd()` probe and non-existent `ouros-provision`; `test-ouros-utcp.py` (2/2 OK), `test-ouros-release-attest.py` (2/2 OK including `--out` and non-zero grade exit), `nix fmt --fail-on-change nix/modules/core/ouros-cli.nix` PASS.
