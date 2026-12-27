## Objective
Restrict metadata logging for alerts 4147, 4148, 4050, 4049, 4048 and 3159.

## Workflow/Session IDs
codex-20261226-201401-cu0804

## Delegation Decision
The assigned worker handled three CLIs. The orchestrator owns integration.

## Commands Executed
```sh
python3 -m py_compile scripts/security/aq-cred-radar scripts/governance/check-review-disposition.py scripts/ai/aq-provision-signer-key
python3 scripts/ai/aq-provision-signer-key --self-test
python3 scripts/testing/test-review-disposition-check.py
bash scripts/testing/check-harness-first-pr-evidence-gate.sh
```

## Validation Evidence
Command 1 exited 0.
```

```
Command 2 exited 0.
```
aq-provision-signer-key: self-test PASS (keygen + allowlist replace/rotate)

```
Command 3 exited 0.
```
......................./nix/store/y3jxvficjq2rpxvbfn49sbhb2amrlpvr-python3-3.14.10-env/lib/python3.14/tempfile.py:538: ResourceWarning: Implicitly cleaning up <HTTPError 404: 'Not Found'>
  _warnings.warn(self.warn_message, ResourceWarning)
/nix/store/y3jxvficjq2rpxvbfn49sbhb2amrlpvr-python3-3.14.10-env/lib/python3.14/unittest/case.py:615: ResourceWarning: unclosed <socket.socket fd=3, family=2, type=1, proto=0, laddr=('127.0.0.1', 37097)>
  result = method()
ResourceWarning: Enable tracemalloc to get the object allocation traceback
................................
----------------------------------------------------------------------
Ran 55 tests in 17.805s

OK
review rebound: 20958e5beb99 to 88a43f28b675 (PR diff unchanged)
review rebound: dd5d557ae4da to 0fb4c2deb252 (PR diff unchanged)

```
Command 4 exited 0.
```
PASS: no changed files in diff; skipping

```
## Rollback Plan
Reverse the scoped patch during integration.

## Residual Risk
CodeQL closure awaits scanning. The evidence gate skipped the empty diff.

## Hint Feedback
Preserve existing JSON keys while filtering nested metadata.
