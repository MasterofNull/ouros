## Objective

Register four authoritative Dutch government RSS feeds for sovereign workstations, AI governance and internet standards.

## Workflow/Session IDs

FRONTIER-DAWO-1 · 2026-12-30 · origin/main bac687f8f

## Delegation Decision

The delegate verified live feeds, updated the registry and tests, and staged evidence for independent review.

## Commands Executed

- `git fetch origin main` and `git reset --hard origin/main`
- Python `urllib.request.urlopen` and `xml.etree.ElementTree.fromstring` with RSS channel item counts
- `python3 scripts/testing/test-radar-ingest.py` before and after changes
- `python3 -m py_compile scripts/testing/test-radar-ingest.py`
- `python3 scripts/governance/check-python-types.py --staged`
- Python `jsonschema.validate` against `config/schemas/frontier-radar.schema.json` and ID set cardinality check

## Validation Evidence

| Feed | HTTP | Parsed RSS items |
| --- | --- | --- |
| dawo-core | 200 | 1 |
| minbzk-dawo | 200 | 11 |
| minbzk-amt | 200 | 30 |
| internet-nl | 200 | 30 |

Pre-fix and post-fix runs both returned ALL RADAR INGEST TESTS PASSED. Active counts rose from 18/71/21 to 22/71/21. Schema validation passed with 114 unique IDs. Compilation passed. Basedpyright and Ruff each reported zero findings.

## Rollback Plan

Revert the four entries and matching test assertions together, restore the original tier counts and rerun the ingest suite.

## Residual Risk

Feed availability and item counts can change. Live checks covered retrieval and parsing. Relevance filtering can exclude individual items.

## Hint Feedback

Deep scanning selects the RSS reader by type. All four sources use the supported runtime_systems category.
