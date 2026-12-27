## Objective
Address A1 review findings for catalog lookup, model storage, download validation and browser polling.

## Workflow/Session IDs
Base 86a977658. Delegate codex-20261226-195055-hlt73q. Reviews gemini-20261226-191911-4bro9l and claude-20261226-193322-z9fii5.

## Delegation Decision
One bounded delegate owns the fixes and tests. The orchestrator owns integration.

## Commands Executed
- python3 -m py_compile scripts/system/ouros-acquire scripts/testing/test-ouros-acquire.py
- python3 scripts/testing/test-ouros-acquire.py
- python3 scripts/testing/test-ci-checks-manifest.py

## Validation Evidence
Compilation succeeded. All 10 acquisition tests and nine manifest checks passed. Tests used a temporary package layout and mocked HTTP responses and user IDs.

## Rollback Plan
Revert the integrated slice and reapply the prior NixOS configuration. Verify the shared directory mode.

## Residual Risk
Live desktop permissions, browser behavior and host VRAM detection remain unverified. ZIP verification checks the signature only.

## Hint Feedback
Use the shipped catalog in tests and retain partial downloads during polling to exercise the completion guard.
