# Netwatch Nix module

## Objective
Correct the TCP probe, procfs access and CI triggers.

## Workflow/Session IDs
NETWATCH-2 / codex-20261229-041506-zkw1s4

## Delegation Decision
Direct orchestrator dispatch for six review findings.

## Commands Executed
```sh
nix-instantiate --parse nix/modules/security/netwatch.nix >/dev/null
nix-instantiate --parse nix/modules/security/default.nix >/dev/null
python3 -m py_compile scripts/testing/test-netwatch-nix-module.py
python3 scripts/testing/test-netwatch-nix-module.py
ruff check scripts/testing/test-netwatch-nix-module.py
bash scripts/governance/tier0.d/check-ci-test-coverage.sh
```

## Validation Evidence
```text
$ nix-instantiate --parse nix/modules/security/netwatch.nix >/dev/null
exit 0
$ nix-instantiate --parse nix/modules/security/default.nix >/dev/null
exit 0
$ python3 -m py_compile scripts/testing/test-netwatch-nix-module.py
exit 0
$ python3 scripts/testing/test-netwatch-nix-module.py
Netwatch checks passed
exit 0
$ ruff check scripts/testing/test-netwatch-nix-module.py
All checks passed!
exit 0
$ bash scripts/governance/tier0.d/check-ci-test-coverage.sh
[tier0.d/check-ci-test-coverage] PASS (1029 tests: 941 declared, 88 exempt)
exit 0
```

## Rollback Plan
Revert the integrated NETWATCH-2 patch as a unit.

## Residual Risk
Live probe events and Tetragon process visibility remain unverified.

## Hint Feedback
The coverage command reports test counts. Check the two Nix paths in tests-misc-n-r directly.
