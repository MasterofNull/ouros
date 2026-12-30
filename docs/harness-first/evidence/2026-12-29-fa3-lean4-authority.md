# FA-3 Lean 4 authority

## Objective
Prove four authority invariants and check the Python decisions.

## Workflow/Session IDs
FA-3

## Delegation Decision
One delegated implementation slice with independent review reserved for the orchestrator.

## Commands Executed
```sh
ruff check scripts/governance/ouros-authority-prove scripts/testing/test-ouros-authority-prove.py
basedpyright scripts/governance/ouros-authority-prove scripts/testing/test-ouros-authority-prove.py
python3 scripts/testing/test-ouros-authority-prove.py
python3 scripts/testing/test-ouros-cli.py
git diff --stat origin/main -- config/ci-checks.json
bash scripts/governance/tier0.d/check-sterility-leak-guard.sh --pre-commit
python3 scripts/governance/ouros-authority-prove --json --run-lean
```

## Validation Evidence
The injected sorryAx failed before compilation.
```
{"status": "fail", "lean_checked": false, "cases_checked": 64, "violations": 1, "lean_sorry_count": 0}
```

Post-fix output in command order.
```
All checks passed!
0 errors, 0 warnings, 0 notes
.....
----------------------------------------------------------------------
Ran 5 tests in 1.957s

OK
PASS syntax, help, list, version, unknown command
PASS exact dispatch arguments
PASS Nix install and compatibility links
 config/ci-checks.json | 8 ++++++--
 1 file changed, 6 insertions(+), 2 deletions(-)
[tier0.d/check-sterility-leak-guard] PASS
'no_self_review' depends on axioms: [propext]
'exact_sha_binding' depends on axioms: [propext]
'owner_only_irreversible' depends on axioms: [propext]
'deny_by_default_intake' does not depend on any axioms
authority-ok

{"status": "pass", "lean_checked": true, "cases_checked": 64, "violations": 0, "lean_sorry_count": 0}
```

## Rollback Plan
Revert the integrated FA-3 change as a unit.

## Residual Risk
The finite Python checks use two representative lanes. Lean proves the predicates for arbitrary strings. The wiring gate selected zero targets.

## Hint Feedback
The installed Lean compiler supported direct verification.
