# Objective
Restore contracts-boundaries by replacing computed getattr at ouros-admission-v3 line 40 with static SHA reads.

## Workflow/Session IDs
FIX-MAIN-BOUNDARIES-ADMISSION-1 / codex-20270102-050200-wpyyn4

## Delegation Decision
Codex handled the bounded fix. The orchestrator owns integration.

## Commands Executed
- `python3 -m py_compile scripts/governance/ouros-admission-v3`
- `python3 scripts/testing/test-admission-v3.py`
- `target/release/harness-contracts --root . boundaries`
- `./scripts/governance/ouros-preflight --json`

## Validation Evidence
All exited 0. Three tests passed. Boundaries scanned 1614 files with zero new violations. Preflight returned `{"ok": true}`.

## Rollback Plan
Revert the hotfix commit with approval. This restores the reported CI failure.

## Residual Risk
The static tuple reads both parsed arguments before validating either SHA.

## Hint Feedback
Use explicit argument attributes for fixed admission fields.
