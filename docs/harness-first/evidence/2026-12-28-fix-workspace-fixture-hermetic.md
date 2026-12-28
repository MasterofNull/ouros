## Objective

Keep workspace reset independent of the developer's checkout and home.

## Workflow/Session IDs

codex-20261228-130039-hynexg

## Delegation Decision

The assigned delegate isolated the fixture. The orchestrator owns integration.

## Commands Executed

## Validation Evidence

The reported CI failure did not reproduce locally. The original fixture already inherited a temporary HOME and explicitly selected the checkout through AQ_REPO_ROOT. Both now point to the fixture containing a minimal layout.

Before the change

```text
HOME=/tmp/nonexistent python3 scripts/testing/test-aq-workspace.py
.......................
----------------------------------------------------------------------
Ran 23 tests in 3.259s

OK
```

After the change

```text
HOME=/tmp/hermetic-home python3 scripts/testing/test-aq-workspace.py
.......................
----------------------------------------------------------------------
Ran 23 tests in 3.073s

OK
```

After the change

```text
HOME=/tmp/hermetic-test-home python3 scripts/testing/test-aq-workspace.py
.......................
----------------------------------------------------------------------
Ran 23 tests in 3.055s

OK
```

Additional checks used `python3 -m py_compile scripts/testing/test-aq-workspace.py`, `python3 scripts/governance/check-python-types.py --staged` and `git diff --cached --check`.

## Artifacts

scripts/testing/test-aq-workspace.py and this record.

## Rollback Plan

Revert the fixture change and its evidence together.

## Hint Feedback

Inspect the subprocess environment directly because setUp overrides the caller's HOME.
