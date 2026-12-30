# FA-4 split-conformal routing gate

## Objective
Calibrate local routing with the capped split-conformal rank and escalate scores above the threshold.

## Workflow/Session IDs
FA-4, 2026-12-29

## Delegation Decision
Bounded implementation and validation for orchestrator review.

## Commands Executed
```sh
python3 -m unittest scripts/testing/test-ouros-conformal-gate.py
nix-instantiate --parse nix/modules/core/ouros-cli.nix >/dev/null
bash -n scripts/system/ouros
python3 scripts/governance/check-python-types.py --staged
bash scripts/governance/check-script-header-standards.sh --changed --base HEAD --head "$(git write-tree)"
bash scripts/governance/tier0.d/check-active-wiring.sh
bash scripts/governance/tier0.d/check-sterility-leak-guard.sh --pre-commit
git diff --cached --check
ruff check scripts/ai/ouros-conformal-gate scripts/testing/test-ouros-conformal-gate.py
python3 -m py_compile scripts/ai/ouros-conformal-gate scripts/testing/test-ouros-conformal-gate.py
basedpyright scripts/ai/ouros-conformal-gate scripts/testing/test-ouros-conformal-gate.py
```

## Validation Evidence
All commands exited 0. Silent checks produced no output. The staged Python and header checks each counted one file. Direct lint and type checks covered both scripts.

`python3 -m unittest scripts/testing/test-ouros-conformal-gate.py`

```text
....
----------------------------------------------------------------------
Ran 4 tests in 2.483s

OK
```

`python3 scripts/governance/check-python-types.py --staged`

```text
PASS: python type/lint gate, 1 files, {'basedpyright': 0, 'ruff': 0} within baseline
```

`bash scripts/governance/check-script-header-standards.sh --changed --base HEAD --head "$(git write-tree)"`

```text
[script-header] PASS: header standards validated (1 files checked).
```

`bash scripts/governance/tier0.d/check-active-wiring.sh`

```text
PASS [active-wiring]: 1 target(s) checked, all wired into active callers.
```

`bash scripts/governance/tier0.d/check-sterility-leak-guard.sh --pre-commit`

```text
[tier0.d/check-sterility-leak-guard] PASS
```

`ruff check scripts/ai/ouros-conformal-gate scripts/testing/test-ouros-conformal-gate.py`

```text
All checks passed!
```

`basedpyright scripts/ai/ouros-conformal-gate scripts/testing/test-ouros-conformal-gate.py`

```text
0 errors, 0 warnings, 0 notes
```

## Rollback Plan
Revert the gate, tests, package and command registrations, CI entries and evidence together.

## Residual Risk
Exchangeability is required. The finite threshold guarantees rank divided by n + 1. At alpha 0.05 and n below 19, the cap prevents the requested 95% guarantee. Deployment and live routing remain pending.

## Hint Feedback
Check the reported coverage lower bound against the target before relying on a calibration sample.
