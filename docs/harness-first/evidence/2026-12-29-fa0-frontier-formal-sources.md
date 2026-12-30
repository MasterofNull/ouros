# FA-0 Frontier Radar sources

## Objective
Track eight official formal assurance and security sources.

## Workflow/Session IDs
FA-0 / codex-20261229-163923-kcd05a

## Delegation Decision
One bounded registry update.

## Commands Executed
```sh
python3 scripts/testing/test-radar-ingest.py
python3 -c 'import json,jsonschema
d=json.load(open("config/frontier-radar-registry.json"))
ids=[s["id"] for s in d["sources"]]
assert len(ids)==len(set(ids))==110
print("110 unique IDs")
jsonschema.validate(d,json.load(open("config/schemas/frontier-radar.schema.json")))
assert all(s["active"] and s["type"]=="rss" and s["category"]=="formal_verification" for s in d["sources"][-8:])
print("Schema passed. Eight active formal_verification RSS sources.")'
python3 scripts/testing/test-radar-ingest.py
ruff check scripts/testing/test-radar-ingest.py
python3 -m py_compile scripts/testing/test-radar-ingest.py
```

## Validation Evidence
At f209ef43b the first run stopped after one failure in test_community.
```
assert Counter(s["trust_tier"] for s in data["sources"] if s["active"]) == dict(zip(tiers, [10, 71, 21], strict=True))
AssertionError
```

After updating the feeds and counts, the registry checks printed
```
110 unique IDs
Schema passed. Eight active formal_verification RSS sources.
```

The second test run exited 0 with zero failures. Final output
```
PASS: v2.3.0 schema, 18/71/21 active sources, trust weights, noise and review policy
PASS: aq-radar-ingest lifecycle (list, discover, persistence) verified
ALL RADAR INGEST TESTS PASSED
```

Ruff printed `All checks passed!` and py_compile exited 0 silently.

The NIST feed at https://www.nist.gov/blogs/cybersecurity-insights/rss.xml returned HTTP 200 with the radar user agent. ElementTree parsed 40 RSS items.

## Rollback Plan
Restore the registry and ingest test from the pre-FA-0 origin/main baseline b89d6f6fa49afd2c8e64a17e94bff18085cee2cb to remove the eight entries and revert the test. Remove this evidence file.

## Residual Risk
Live collection remains unverified.

## Hint Feedback
Deep scans route rss sources to the Atom and RSS parser. Use GitHub release feeds and the NIST Cybersecurity Insights feed.
