# Fix: Live `0.10.5` Model Catalog/Profile Freshness & `ai-gap-import` SQL Probe Filter

## Objective

Resolve the two remaining live QA Phase 0 / systemd alerts at root cause:
1. Refresh `config/model-profile.json` via a live `aq-model-eval --force` probe against `http://127.0.0.1:8080` and verify `config/model-catalog.yaml` against `/var/lib/llama-cpp/models/active.gguf` (`0.10.5`).
2. Filter trivial SQL health-probe strings (`SELECT 1`, `SELECT 1; SELECT 2`) in `scripts/ai/aq-gap-import` so `ai-gap-import.service` does not burn local LLM timeouts trying to generate knowledge docs for SQL probes.

## Workflow/Session IDs

- Session: `Simurg@gemini/antigravity#d1c55c11`
- Branch: `fix/gap-import-and-model-freshness`

## Delegation Decision

- Author lane: `gemini` (bounded 4-file maintenance/bugfix slice).
- Reviewer lane: independent (`codex,sonnet,opus` via `aq-land`).

## Commands Executed

```bash
python3 scripts/testing/test-model-catalog-freshness.py
scripts/ai/aq-model-eval --force --profile-path config/model-profile.json
scripts/ai/aq-model-eval --status
python3 scripts/testing/test-model-catalog-freshness.py
python3 scripts/testing/test-aq-gap-import.py
bash -n scripts/ai/aq-gap-import
ruff check scripts/testing/test-aq-gap-import.py
basedpyright scripts/testing/test-aq-gap-import.py
scripts/governance/tier0-validation-gate.sh --pre-commit
```

## Validation Evidence

### Pre-Fix Failure Evidence (against `origin/main`)

```text
$ python3 scripts/testing/test-model-catalog-freshness.py
AssertionError: model profile review is stale
```

Live `ai-gap-import.service` journal showed `Generating explanation for: SELECT 1` and `Generating explanation for: SELECT 1; SELECT 2` timing out in `delegate-to-local` after 3 minutes each.

### Post-Fix Validation Evidence

Live probe against `http://127.0.0.1:8080`:
- `active.gguf -> /var/lib/llama-cpp/models/Qwen3.6-35B-A3B-UD-Q4_K_XL.gguf` (declared in `config/model-catalog.yaml` as `qwen3.6-35b`)
- `measured_tps_output: 1.6`, `context_length: 262144`, `throughput_source: "live_probe"`

```text
$ python3 scripts/testing/test-model-catalog-freshness.py
PASS: model catalog/profile freshness telemetry is wired

$ python3 scripts/testing/test-aq-gap-import.py
..................
Ran 18 tests in 6.534s
OK

$ ruff check scripts/testing/test-aq-gap-import.py
All checks passed!

$ basedpyright scripts/testing/test-aq-gap-import.py
0 errors, 0 warnings, 0 notes
```

## Rollback Plan

Revert the PR commit (`git revert <sha>`).

## Residual Risk

None; `is_trivial` regex matches only bare `SELECT <digits>` / semicolon-delimited probe statements and leaves technical SQL queries intact.

## Hint Feedback

`aq-model-eval --force --profile-path` probed live `:8080` cleanly in 40s with zero manual timestamp edits.
