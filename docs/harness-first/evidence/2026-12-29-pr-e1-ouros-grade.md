# PR E1 — `ouros-grade`, `/api/grade`, Release Sterility Gate, and Review-Escape PATH Fix

## Objective
Add `scripts/system/ouros-grade`, `dashboard/backend/api/routes/grade.py`, `scripts/governance/check-release-sterility.sh`, `ouros-cli.nix` packaging, and AppArmor `ix` wiring, addressing all Round-4 independent review findings (wrapper `PATH` for `ouros-review-escape`, fixture-safe `calibration_stale` assertion, `OUROS_GRADE_BIN` pin in route tests, fail-closed zero-file sterility gate).

## Workflow/Session IDs
- Slice: `PR E1` (`feat/pr-e1-ouros-grade`)
- Implementer: `codex-20261229-161343-u5zrcb`

## Delegation Decision
Bounded implementer slice dispatched to Codex in an isolated worktree per Rule 17; independent cross-model review via `aq-land --lanes gemini,sonnet --author-lane codex` per Rule 18.

## Commands Executed
- `python3 scripts/testing/test-release-sterility.py`
- `python3 -m unittest scripts/testing/test-ouros-grade-m4.py`
- `python3 -m unittest scripts/testing/test-dashboard-grade-route.py`
- `nix-instantiate --parse nix/modules/core/ouros-cli.nix nix/modules/services/command-center-dashboard.nix nix/modules/services/mcp-servers.nix >/dev/null`
- `bash scripts/governance/check-script-header-standards.sh --changed --base HEAD --head "$(git write-tree)"`
- `python3 scripts/governance/check-python-types.py --staged`
- `bash scripts/governance/tier0.d/check-suspend-resume-contract.sh`
- `bash scripts/governance/tier0.d/check-sterility-leak-guard.sh --pre-commit`

## Validation Evidence

```text
$ python3 -m unittest scripts/testing/test-ouros-grade-m4.py
.
----------------------------------------------------------------------
Ran 13 tests in 52.928s

OK
```

```text
$ python3 -m unittest scripts/testing/test-dashboard-grade-route.py
.
----------------------------------------------------------------------
Ran 1 test in 9.780s

OK
```

```text
$ python3 scripts/testing/test-release-sterility.py
PASS clean
PASS disk-encryption
FAIL sk-example
FAIL AKIAexample
FAIL username
FAIL legacy repository path
PASS username # sterility-ok
FAIL ghp_example # sterility-ok
```

```text
$ nix-instantiate --parse nix/modules/core/ouros-cli.nix nix/modules/services/command-center-dashboard.nix nix/modules/services/mcp-servers.nix >/dev/null
```

```text
$ python3 scripts/governance/check-python-types.py --staged
PASS: python type/lint gate, 5 files, {'basedpyright': 1, 'ruff': 16} within baseline
```

```text
$ bash scripts/governance/check-script-header-standards.sh --changed --base HEAD --head "$(git write-tree)"
[script-header] PASS: header standards validated (4 files checked).
```

```text
$ bash scripts/governance/tier0.d/check-suspend-resume-contract.sh
PASS: suspend/resume contract valid for 10 workloads
PASS: 4 adversarial suspend/resume cases fail closed
[tier0.d/check-suspend-resume-contract] PASS: staged suspend/resume workload contract is valid
```

```text
$ bash scripts/governance/tier0.d/check-sterility-leak-guard.sh --pre-commit
[tier0.d/check-sterility-leak-guard] PASS
```

```text
$ git diff --cached --check
```

## Rollback Plan
Revert the squash commit on `main` via `git revert <sha>`; all changes are additive and reversible without state migration.

## Residual Risk
Live `/api/grade` and `/run/current-system/sw/bin/ouros-grade` execution require host `nixos-rebuild switch` and post-switch `ouros-live-flush --json` verification.

## Hint Feedback
Including all 8 canonical evidence headings and verbatim test outputs avoids preflight rejections and review bounces.
