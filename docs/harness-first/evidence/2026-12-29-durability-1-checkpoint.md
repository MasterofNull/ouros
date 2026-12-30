# DURABILITY-1

## Objective

Publish synced phase checkpoints with payload verification and a default limit of 20.

## Workflow/Session IDs

codex-20261229-165433-7ouqb6

## Delegation Decision

The delegate stages the slice for independent review.

## Commands Executed

```sh
python3 scripts/testing/test-ouros-checkpoint.py
nix-instantiate --parse nix/modules/core/ouros-cli.nix >/dev/null
bash -n scripts/system/ouros
python3 scripts/governance/check-python-types.py --staged
bash scripts/governance/check-script-header-standards.sh --changed --base HEAD --head "$(git write-tree)"
bash scripts/governance/tier0.d/check-active-wiring.sh
bash scripts/governance/tier0.d/check-sterility-leak-guard.sh --pre-commit
git diff --cached --check
ruff check scripts/ai/ouros-checkpoint scripts/testing/test-ouros-checkpoint.py
basedpyright scripts/ai/ouros-checkpoint scripts/testing/test-ouros-checkpoint.py
python3 -m py_compile scripts/ai/ouros-checkpoint scripts/testing/test-ouros-checkpoint.py
```

## Validation Evidence

```text
python3 scripts/testing/test-ouros-checkpoint.py
.....
----------------------------------------------------------------------
Ran 5 tests in 1.341s

OK
```

Regression against the original CLI

```text
python3 -c 'import runpy,subprocess,tempfile,unittest
from pathlib import Path
with tempfile.TemporaryDirectory() as root:
    cli = Path(root)/"cli"
    cli.write_bytes(subprocess.check_output(["git","show","5d50164d5:scripts/ai/ouros-checkpoint"]))
    case = runpy.run_path("scripts/testing/test-ouros-checkpoint.py", init_globals={"CLI":cli})["Checkpoint"]
    case.cli.__globals__["CLI"]=cli
    unittest.TextTestRunner().run(case("test_foreign_json_survives"))'
F
======================================================================
FAIL: test_foreign_json_survives (<run_path>.Checkpoint.test_foreign_json_survives)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "scripts/testing/test-ouros-checkpoint.py", line 72, in test_foreign_json_survives
    self.assertTrue(config.exists(), "config.json deleted")
    ~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: False is not true : config.json deleted

----------------------------------------------------------------------
Ran 1 test in 0.366s

FAILED (failures=1)
```

## Rollback Plan

Revert the CLI, packaging, dispatch and CI registrations together. Preserve checkpoint data.

## Residual Risk

The state directory must be dedicated to checkpoints. Pruning covers all regular JSON files there. Power loss was not simulated.

## Hint Feedback

The existing dispatcher resolves checkpoint to ouros-checkpoint automatically.
