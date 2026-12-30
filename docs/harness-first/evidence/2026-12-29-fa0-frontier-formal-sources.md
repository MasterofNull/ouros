# FA-0 Frontier Radar sources

## Objective
Track eight official formal assurance and security sources.

## Workflow/Session IDs
FA-0 / codex-20261229-163923-kcd05a

## Delegation Decision
One bounded registry update.

## Commands Executed
```sh
python3 -c 'import json; d=json.load(open("config/frontier-radar-registry.json")); print(type(d).__name__, len(d.get("sources", d)))'
bash scripts/governance/tier0.d/check-sterility-leak-guard.sh --pre-commit
git diff --cached --check
```

## Validation Evidence
```
dict 110
[tier0.d/check-sterility-leak-guard] PASS
```
The staged diff check returned empty output. All 110 IDs are unique.

## Rollback Plan
Revert the eight added entries and this evidence record.

## Residual Risk
Live collection remains unverified.

## Hint Feedback
Use the existing web_json type for official pages.
