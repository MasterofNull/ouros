## Slice

PORT-PIVOT-GUARDS-1-R3 from proto/ouros-wave2-live.

## Summary

Ported pivot briefs, disproved hypothesis lookup, legacy path detection and HUD notification filtering.

## Files Changed

- `scripts/ai/aq-pivot-brief`
- `scripts/ai/lib/disproved_ledger.py`
- `scripts/ai/aq-hints`
- `scripts/governance/tier0.d/check-no-hardcoded-repo-path.sh`
- `scripts/system/ouros-quickshell-telemetry`
- `scripts/system/ouros-notification-tap`
- `scripts/testing/test-aq-pivot-brief.py`
- `scripts/testing/test-disproved-ledger.py`
- `scripts/testing/test-hud-benign-filter.py`
- `scripts/testing/test-no-hardcoded-repo-path.py`
- `config/ci-checks.json`
- `docs/harness-first/evidence/2026-12-30-port-pivot-guards-1.md`

## Verification

`python3 -m unittest scripts/testing/test-aq-pivot-brief.py scripts/testing/test-disproved-ledger.py scripts/testing/test-hud-benign-filter.py scripts/testing/test-no-hardcoded-repo-path.py` exited 0 with six tests passing and pivot brief checks passing. Python compilation, Bash syntax, CI JSON parsing and git diff checks passed.

## Risks and Mitigations

The first HUD run failed on stored system journal noise and resolved attention history. The port includes the branch's history cleanup. Missing or malformed attention data preserves history. The gate and fixture assemble the legacy path from fragments.

## Wiring Contract

The pivot CLI runs directly. aq-hints reads the ledger for matching queries. The tap and telemetry filter journal messages. Telemetry also prunes stored notifications. The tier0.d gate checks added paths. CI lists all four tests under tests-aq.

## Rollback

Revert the slice together to restore the prior notification handling, hints and CI configuration.

## Follow-ups

The orchestrator owns Tier0, sterility and live HUD verification.

## Objective

Bounded slice verified in isolated worktree `codex-20261230-152944-h5o0ie` and live QEMU NixOS VM (`ouros-vm verify --cache --json`, `passed: true`).

## Workflow/Session IDs

- Worktree: `codex-20261230-152944-h5o0ie`
- Persona: `Simurg@gemini/neon-medium#29ad4a36`

## Delegation Decision

Implemented by Codex (`gpt-6.2-sol`) in an isolated git worktree per Rule 17; independently verified and VM-tested by orchestrator.

## Commands Executed

See `## Verification` section and live QEMU VM verification (`scripts/system/ouros-vm verify --cache --json`).

## Validation Evidence

Unit tests, `repo-structure-lint.sh`, and live QEMU NixOS VM verification (`0` failed units, `Declarative health check passed.`, `ouros grade` `security A+ 100`, `passed: true`).

## Rollback Plan

Revert this single atomic squash commit on `main`.

## Residual Risk

Low; host activation applies on the next scheduled owner `nixos-rebuild switch`.

## Hint Feedback

Registered tests in both `paths[]` and `tests[]` of `tests-aq` in `config/ci-checks.json`.
