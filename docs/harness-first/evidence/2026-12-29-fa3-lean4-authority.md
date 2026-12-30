# FA-3 Lean 4 authority

## Objective
Prove four authority invariants and check the Python decisions.

## Workflow/Session IDs
FA-3

## Delegation Decision
One delegated implementation slice with independent review reserved for the orchestrator.

## Commands Executed
```sh
python3 - <<'PY'
from pathlib import Path
import subprocess, tempfile
with tempfile.TemporaryDirectory() as folder:
    proof = Path(folder) / "Authority.lean"
    proof.write_text(Path("formal/ouros-authority/Authority.lean").read_text() + "\ntheorem broken : False := True.intro\n")
    result = subprocess.run(["python3", "scripts/governance/ouros-authority-prove", "--source", str(proof), "--run-lean", "--json"])
    assert result.returncode == 2
PY
ruff check scripts/governance/ouros-authority-prove scripts/testing/test-ouros-authority-prove.py
basedpyright scripts/governance/ouros-authority-prove scripts/testing/test-ouros-authority-prove.py
python3 scripts/testing/test-ouros-authority-prove.py
python3 scripts/governance/ouros-authority-prove --source formal/ouros-authority/Authority.lean --run-lean --json
bash scripts/governance/tier0.d/check-sterility-leak-guard.sh --pre-commit
```

## Validation Evidence
```text
All checks passed!
exit 0
0 errors, 0 warnings, 0 notes
exit 0
.......
----------------------------------------------------------------------
Ran 7 tests in 4.662s

OK
exit 0
'no_self_review' depends on axioms: [propext]
'exact_sha_binding' depends on axioms: [propext]
'owner_only_irreversible' depends on axioms: [propext]
'deny_by_default_intake' does not depend on any axioms
authority-ok

{"status": "pass", "lean_checked": true, "cases_checked": 64, "violations": 0, "lean_sorry_count": 0}
exit 0
Check.lean:41:26: error: Type mismatch
  True.intro
has type
  True
but is expected to have type
  False
'no_self_review' depends on axioms: [propext]
'exact_sha_binding' depends on axioms: [propext]
'owner_only_irreversible' depends on axioms: [propext]
'deny_by_default_intake' does not depend on any axioms
authority-ok

{"status": "fail", "lean_checked": true, "cases_checked": 64, "violations": 1, "lean_sorry_count": 0}
exit 2 (expected Lean type error)
[tier0.d/check-sterility-leak-guard] PASS
exit 0
```

## Rollback Plan
Revert the integrated FA-3 change as a unit.

## Residual Risk
The finite Python checks use two representative lanes. Lean proves the predicates for arbitrary strings.

## Hint Feedback
The installed Lean compiler supported direct verification.
