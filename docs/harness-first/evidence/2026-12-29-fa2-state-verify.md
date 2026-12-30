# FA-2 state verification

## Objective
Explore three-agent lease interleavings and boot rollback decisions.

## Workflow/Session IDs
FA-2 · codex-20261229-163349-3gjhxb

## Delegation Decision
The delegated slice covers the checker, tests and registration.

## Commands Executed
```sh
python3 -m py_compile scripts/governance/ouros-state-verify scripts/testing/test-ouros-state-verify.py
python3 -m unittest scripts/testing/test-ouros-state-verify.py
python3 scripts/governance/ouros-state-verify --json
nix-instantiate --parse nix/modules/core/ouros-cli.nix >/dev/null
bash -n scripts/system/ouros
python3 scripts/governance/check-python-types.py --staged
bash scripts/governance/check-script-header-standards.sh --changed --base HEAD --head "$(git write-tree)"
bash scripts/governance/tier0.d/check-active-wiring.sh
bash scripts/governance/tier0.d/check-sterility-leak-guard.sh --pre-commit
ruff check scripts/governance/ouros-state-verify scripts/testing/test-ouros-state-verify.py
```

## Validation Evidence
All commands exited 0. Silent commands produced no output.


```text
$ python3 -m unittest scripts/testing/test-ouros-state-verify.py
..
----------------------------------------------------------------------
Ran 2 tests in 0.233s

OK
```

```text
$ python3 scripts/governance/ouros-state-verify --json
{"status": "pass", "models": {"task_lease": {"states_explored": 4, "transitions": 40, "violations": 0}, "boot_verify": {"states_explored": 4, "transitions": 3, "violations": 0}}}
```



```text
$ python3 scripts/governance/check-python-types.py --staged
PASS: python type/lint gate, 1 files, {'basedpyright': 0, 'ruff': 0} within baseline
```

```text
$ bash scripts/governance/check-script-header-standards.sh --changed --base HEAD --head "$(git write-tree)"
[script-header] PASS: header standards validated (1 files checked).
```

```text
$ bash scripts/governance/tier0.d/check-active-wiring.sh
PASS [active-wiring]: 0 target(s) checked, all wired into active callers.
```

```text
$ bash scripts/governance/tier0.d/check-sterility-leak-guard.sh --pre-commit
[tier0.d/check-sterility-leak-guard] PASS
```

```text
$ ruff check scripts/governance/ouros-state-verify scripts/testing/test-ouros-state-verify.py
All checks passed!
```

## Rollback Plan
Revert the six FA-2 changes together.

## Residual Risk
Renewal preserves ownership. Expiry is an explicit event. The models do not exercise runtime timing or persistence. The wiring guard selected zero targets.

## Hint Feedback
The injected faults exercise both counterexample paths.
