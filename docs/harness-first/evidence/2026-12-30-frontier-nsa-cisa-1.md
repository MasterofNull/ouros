## Objective

Register NSA Ghidra releases and CISA advisories as active authoritative feeds.

## Workflow/Session IDs

FRONTIER-NSA-CISA-1 / codex-20261230-055201-cuvwn6

## Delegation Decision

One delegate verified both feeds and updated the registry and ingest test.

## Commands Executed

    python3 scripts/testing/test-radar-ingest.py
    jq empty config/frontier-radar-registry.json
    ruff check scripts/testing/test-radar-ingest.py
    python3 -m py_compile scripts/testing/test-radar-ingest.py
    bash -n scripts/governance/check-script-header-standards.sh
    git add -A
    bash scripts/governance/check-script-header-standards.sh --changed --base origin/main --head $(git write-tree)
    python3 scripts/governance/check-python-types.py --staged

## Validation Evidence

Python urllib and ElementTree parsed both live responses on 2026-12-30.

- nsa-ghidra returned HTTP 200 with 10 Atom entries.
- cisa-advisories returned HTTP 200 with 30 RSS items.

The updated test failed against the original registry. Output excerpt with local paths omitted.

    $ python3 scripts/testing/test-radar-ingest.py
    assert Counter(s["trust_tier"] for s in data["sources"] if s["active"]) == dict(zip(tiers, [24, 71, 21], strict=True))
    AssertionError

After registration, all 116 sources passed the registry checks.

    ALL RADAR INGEST TESTS PASSED

JSON, lint and syntax checks passed.

## Rollback Plan

Revert both registry entries and their test expectations together.

## Residual Risk

Feed counts vary over time. The CISA feed covers all advisories.

## Hint Feedback

Use namespace-aware Atom entry matching and count RSS items separately.
