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
