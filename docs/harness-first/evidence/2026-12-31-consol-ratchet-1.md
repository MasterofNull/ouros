## Objective

Reject new aq-prefixed scripts and systemd unit names while allowing removals.

## Workflow/Session IDs

CONSOL-RATCHET-1 / codex-20261231-233127-9x4jb5

## Delegation Decision

The headless delegate implemented and tested the gate. The orchestrator owns integration.

## Commands Executed

- python3 scripts/governance/ouros-namespace-audit --write-baseline
- python3 scripts/testing/test-no-new-aq-scripts.py
- bash scripts/governance/tier0.d/check-no-new-aq-scripts.sh
- python3 scripts/testing/test-tier0d-gate-mutation.py
- bash scripts/governance/repo-structure-lint.sh
- bash scripts/governance/check-script-header-standards.sh
- Python compilation and Bash syntax checks

## Validation Evidence

All commands exited zero. The mutation suite passed 58 of 58 cases. CI has 111 unique IDs and zero duplicates. Clean and reduced fixtures passed. Independent script and service additions returned 1. The header checker selected zero scripts.

## Rollback Plan

Revert the slice together with both CI registrations and the mutation coverage entry.

## Residual Risk

The baseline permits restoring previously listed names. Text matching misses dynamically constructed Nix declarations.

## Hint Feedback

The fixture diagnostics identify the rejected name and entry type.
