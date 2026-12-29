# Frontier Radar v2.3.0

## Objective

Add verified feeds and enforce registry integrity.

## Workflow/Session IDs

2026-12-28 · codex-20261228-174243-lq2cj8

## Delegation Decision

Bounded Codex implementation with integration review assigned to the orchestrator.

## Commands Executed

Python requests GET with a nine-second timeout and ElementTree XML title extraction, followed by `python3 -m py_compile scripts/testing/test-radar-ingest.py`, `python3 scripts/testing/test-radar-ingest.py` and `scripts/governance/check-python-types.py --staged`.

## Validation Evidence

All 20 verified endpoints returned HTTP 200 with XML titles. OpenReview returned 403 and was excluded. Schema validation covered every source and the duplicate ID check passed.

AI Labs was dropped pending a verified channel ID. The original ID pointed to an unrelated channel active from 2006 to 2010.

```text
PASS: YouTube Media RSS descriptions pass relevance and trust checks
Scanning 1 radar sources across 5 engineering domains...
  • llama: scanned 1 items (found 1 high-signal)

Deep sweep finished: 1 newly ingested items.
    - [305625663554f8f1] [runtime] Linux kernel regression... (signals: kernel)
Scanning 1 radar sources across 5 engineering domains...
  • llama: scanned 2 items (found 2 high-signal)

Deep sweep finished: 2 newly ingested items.
    - [233bd12503fcfe33] [runtime] Linux kernel regression... (signals: kernel)
    - [82014d1ed63e4784] [runtime] Linux kernel regression... (signals: kernel)
Scanning 1 radar sources across 5 engineering domains...
  • llama: scanned 2 items (found 2 high-signal)

Deep sweep finished: 2 newly ingested items.
    - [305625663554f8f1] [runtime] Linux kernel regression... (signals: kernel)
    - [2610.22043v1] [runtime] Linux kernel regression... (signals: kernel)
PASS: v2.3.0 schema, 10/71/21 active sources, trust weights, noise and review policy
PASS: aq-radar-ingest lifecycle (list, discover, persistence) verified
ALL RADAR INGEST TESTS PASSED
PASS: python type/lint gate, 1 files, {'basedpyright': 0, 'ruff': 0} within baseline
```

## Artifacts

- `config/schemas/frontier-radar.schema.json`
- `config/frontier-radar-registry.json`
- `scripts/testing/test-radar-ingest.py`
- `docs/harness-first/evidence/2026-12-28-frontier-radar-v23.md`

## Residual Risk

Feed availability can change. FOSDEM 2026 is year-specific. Vercel labels its feed Vercel News.

## Rollback Plan

Revert the integrated slice together to restore the v2.2.0 registry, schema and tests.

## Hint Feedback

Check HTTP status and XML titles before admission. Keep live probes separate from deterministic regression tests.
