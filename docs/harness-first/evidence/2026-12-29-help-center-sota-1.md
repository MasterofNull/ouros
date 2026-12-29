# HELP-CENTER-SOTA-1 Evidence

## Objective
Upgrade `scripts/ai/aq-help-center` (`:8890`) backend with SOTA Diátaxis dynamic `docs/` discovery, full-text `/api/search?q=` search, `HEAD` + `GET /health` HTTP hygiene, and a live auto-generated `ouros-*` CLI reference page.

## Workflow/Session IDs
- Author run: `codex-20261229-101232-90d9cs`
- Orchestrator: `Simurg@gemini/neon-medium#29ad4a36`

## Delegation Decision
Bounded 4-file backend slice delegated to Codex (`--role implement --mode edit`, Rule 17); independent review via Sonnet/Gemini (`--lanes sonnet,gemini`, Rule 18).

## Commands Executed
```sh
python3 scripts/testing/test-aq-help-center-sota.py
python3 scripts/testing/test-aq-help-center.py
basedpyright scripts/testing/test-aq-help-center-sota.py
ruff check scripts/testing/test-aq-help-center-sota.py
bash scripts/governance/tier0.d/check-ci-test-coverage.sh
python3 -m py_compile scripts/ai/aq-help-center scripts/testing/test-aq-help-center-sota.py
```

## Validation Evidence
All six commands exited 0. Empty blocks indicate no output.

### `python3 scripts/testing/test-aq-help-center-sota.py`

```text
```

### `python3 scripts/testing/test-aq-help-center.py`

```text
test-aq-help-center: ok
```

### `basedpyright scripts/testing/test-aq-help-center-sota.py`

```text
0 errors, 0 warnings, 0 notes
```

### `ruff check scripts/testing/test-aq-help-center-sota.py`

```text
All checks passed!
```

### `bash scripts/governance/tier0.d/check-ci-test-coverage.sh`

```text
[tier0.d/check-ci-test-coverage] PASS (1033 tests: 945 declared, 88 exempt)
```

### `python3 -m py_compile scripts/ai/aq-help-center scripts/testing/test-aq-help-center-sota.py`

```text
```

## Rollback Plan
Revert `scripts/ai/aq-help-center`, `config/ci-checks.json`, and remove `scripts/testing/test-aq-help-center-sota.py` and this evidence file.

## Residual Risk
Low: preserves all backwards-compatible `DOC_MAP` entries; live `:8890` service activation happens on the next host switch/restart.

## Hint Feedback
Verified `test-aq-help-center.py` compatibility alongside the new SOTA HTTP suite.
