# CI-LOCAL-PARITY-1 R2

## Objective

Check changed Nix files locally with Alejandra and the exclusions in nix/treefmt.nix.

## Workflow/Session IDs

CI-LOCAL-PARITY-1 R2, codex-20270101-114319-88ipia, 2027-01-01.

## Delegation Decision

The orchestrator assigned the gate, mutation coverage, tests-aq registration and evidence to one Codex worker.

## Commands Executed

- `bash -n scripts/governance/tier0.d/check-nix-format.sh`
- `python3 -m py_compile scripts/testing/test-check-nix-format.py scripts/testing/test-tier0d-gate-mutation.py`
- `python3 scripts/testing/test-check-nix-format.py`
- `bash scripts/governance/tier0.d/check-nix-format.sh`
- `bash scripts/governance/tier0.d/check-ci-test-coverage.sh`
- `bash scripts/governance/tier0.d/check-activation-manifest.sh`

## Validation Evidence

All six commands exited 0. Alejandra accepted formatted input and rejected unformatted input. The same unformatted content under templates passed. The default diff contained no Nix changes. CI coverage counted 990 declared tests and 83 exemptions. The activation manifest reported 58 entries, zero failures and zero warnings.

## Rollback Plan

Revert the slice commit to restore the previous gate set and test registrations.

## Residual Risk

An unavailable formatter produces a warning and skips the check. The fixture tests exercise explicit paths. The delegated run leaves full Tier0 validation to the orchestrator.

## Hint Feedback

Use the formatter configuration for exclusions and the Tier0 extension runner for mode dispatch.
