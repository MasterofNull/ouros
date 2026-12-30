# FA-4 split-conformal routing gate

## Objective
Calibrate local routing with the capped split-conformal rank and escalate scores above the threshold or samples below target coverage.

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

### Before the fix

```
AssertionError: 'local_ok' != 'escalate'
- local_ok
+ escalate
```

`python3 scripts/testing/test-ouros-conformal-gate.py`

```
......
----------------------------------------------------------------------
Ran 6 tests in 2.018s

OK
```

`ruff check scripts/ai/ouros-conformal-gate scripts/testing/test-ouros-conformal-gate.py`

```
All checks passed!
```

`basedpyright scripts/ai/ouros-conformal-gate scripts/testing/test-ouros-conformal-gate.py`

```
0 errors, 0 warnings, 0 notes
```

`nix fmt -- --fail-on-change nix/modules/core/ouros-cli.nix`

```
traversed 1 files
emitted 1 files for processing
formatted 1 files (0 changed) in 86ms
```

`bash scripts/governance/tier0.d/check-sterility-leak-guard.sh --pre-commit`

```
[tier0.d/check-sterility-leak-guard] PASS
```

## Rollback Plan
Revert the gate, tests, package and command registrations, CI entries and evidence together.

## Residual Risk
Exchangeability is required. The finite threshold guarantees rank divided by n + 1. At alpha 0.05 and n below 19, the cap prevents the requested 95% guarantee. Deployment and live routing remain pending.

## Hint Feedback
Check the reported coverage lower bound against the target before relying on a calibration sample.
