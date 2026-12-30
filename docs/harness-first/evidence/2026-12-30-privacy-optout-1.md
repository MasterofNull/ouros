## Objective
Provide local broker catalog and opt-out tracking utilities and register two intake candidates.

## Workflow/Session IDs
PRIVACY-OPTOUT-1 · codex-20261230-024101-v9t5ib

## Delegation Decision
The delegate prepared the patch and ran focused checks. The orchestrator owns review and integration.

## Commands Executed
Applied the supplied patch with git apply and set the executable bit.

```sh
python3 scripts/testing/test-ouros-privacy-optout.py
python3 scripts/testing/test-capability-intake.py
ruff check scripts/security/ouros-privacy-optout scripts/testing/test-ouros-privacy-optout.py scripts/testing/test-capability-intake.py
python3 -m py_compile scripts/security/ouros-privacy-optout scripts/testing/test-ouros-privacy-optout.py scripts/testing/test-capability-intake.py
bash -n scripts/system/ouros
nix fmt -- --fail-on-change nix/modules/core/ouros-cli.nix
```

## Validation Evidence
All six commands exited 0. Four opt-out tests passed. Capability intake passed after updating the exact ID set. Ruff reported zero errors and Nix formatting changed zero files.

## Rollback Plan
Revert the integrated change as a unit. Retain user tracker data.

## Residual Risk
The checks cover local behavior. Broker removal outcomes remain unverified.

## Hint Feedback
Update the exact schema ID set when adding registry entries.
