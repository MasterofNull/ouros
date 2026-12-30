# FA-3 Lean 4 authority

## Objective
Prove four authority invariants and check the Python decisions.

## Workflow/Session IDs
FA-3

## Delegation Decision
One delegated implementation slice with independent review reserved for the orchestrator.

## Commands Executed
```sh
lean formal/ouros-authority/Authority.lean
python3 -m unittest scripts/testing/test-ouros-authority-prove.py
python3 scripts/governance/ouros-authority-prove --json --run-lean
nix-instantiate --parse nix/modules/core/ouros-cli.nix >/dev/null
bash -n scripts/system/ouros
ruff check scripts/governance/ouros-authority-prove scripts/testing/test-ouros-authority-prove.py
basedpyright scripts/governance/ouros-authority-prove scripts/testing/test-ouros-authority-prove.py
python3 scripts/governance/ouros-authority-prove --json
python3 scripts/governance/check-python-types.py --staged
bash scripts/governance/check-script-header-standards.sh --changed --base HEAD --head "$(git write-tree)"
bash scripts/governance/tier0.d/check-active-wiring.sh
bash scripts/governance/tier0.d/check-sterility-leak-guard.sh --pre-commit
git diff --cached --check
```

## Validation Evidence
Each command exited zero. Silent commands produced no output, including Lean compilation.

```text
....
----------------------------------------------------------------------
Ran 4 tests in 0.176s

OK
{"status": "pass", "cases_checked": 64, "violations": 0, "lean_sorry_count": 0}
All checks passed!
0 errors, 0 warnings, 0 notes
{"status": "pass", "cases_checked": 64, "violations": 0, "lean_sorry_count": 0}
PASS: python type/lint gate, 1 files, {'basedpyright': 0, 'ruff': 0} within baseline
[script-header] PASS: header standards validated (1 files checked).
PASS [active-wiring]: 0 target(s) checked, all wired into active callers.
[tier0.d/check-sterility-leak-guard] PASS
```

## Rollback Plan
Revert the integrated FA-3 change as a unit.

## Residual Risk
The finite Python checks use two representative lanes. Lean proves the predicates for arbitrary strings. The wiring gate selected zero targets.

## Hint Feedback
The installed Lean compiler supported direct verification.
