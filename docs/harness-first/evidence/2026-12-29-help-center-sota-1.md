# HELP-CENTER-SOTA-1 Evidence

## Objective
Upgrade `scripts/ai/aq-help-center` (`:8890`) backend with SOTA Diátaxis dynamic `docs/` discovery, full-text `/api/search?q=` search, `HEAD` + `GET /health` HTTP hygiene, and a live auto-generated `ouros-*` CLI reference page.

## Workflow/Session IDs
- Author run: `codex-20261229-101232-90d9cs`
- Orchestrator: `Simurg@gemini/neon-medium#29ad4a36`

## Delegation Decision
Bounded 4-file backend slice delegated to Codex (`--role implement --mode edit`, Rule 17); independent review via Sonnet/Gemini (`--lanes sonnet,gemini`, Rule 18).

## Commands Executed
- `python3 scripts/testing/test-aq-help-center-sota.py`
- `python3 scripts/testing/test-aq-help-center.py`
- `python3 -m py_compile scripts/ai/aq-help-center scripts/testing/test-aq-help-center-sota.py`
- `bash scripts/governance/tier0.d/check-ci-test-coverage.sh`

## Validation Evidence
- `python3 scripts/testing/test-aq-help-center-sota.py` — exit 0 (verified `HEAD /`, `GET /health`, `GET /api/catalog`, `GET /api/search?q=`, Diátaxis categories, and `ouros-cli-reference` virtual doc on an ephemeral localhost port).
- `python3 scripts/testing/test-aq-help-center.py` — `test-aq-help-center: ok`
- `ruff check` — 10 existing diagnostics vs 11 baseline (net improvement).
- `bash scripts/governance/tier0.d/check-ci-test-coverage.sh` — `PASS (1032 tests: 944 declared, 88 exempt)`

## Rollback Plan
Revert `scripts/ai/aq-help-center`, `config/ci-checks.json`, and remove `scripts/testing/test-aq-help-center-sota.py` and this evidence file.

## Residual Risk
Low: preserves all backwards-compatible `DOC_MAP` entries; live `:8890` service activation happens on the next host switch/restart.

## Hint Feedback
Verified `test-aq-help-center.py` compatibility alongside the new SOTA HTTP suite.
