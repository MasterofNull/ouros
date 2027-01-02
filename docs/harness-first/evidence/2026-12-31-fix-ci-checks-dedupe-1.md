## Objective
Losslessly deduplicate duplicate check IDs in `config/ci-checks.json` (`tests-aq`, `tests-capability`, `tests-dashboard`, `tests-misc-n-r`) so `aq-land` auto-merging and `test-ci-checks-manifest.py` pass cleanly on `main`.

## Workflow/Session IDs
fix-ci-checks-dedupe-1 / proto-fix-ci-checks-dedupe-1

## Delegation Decision
Two-file hotfix (`config/ci-checks.json` + evidence doc) unblocking all remaining PR merges.

## Commands Executed
- `bash scripts/governance/tier0.d/check-ci-manifest-coverage.sh`
- `bash scripts/governance/tier0.d/check-ci-test-coverage.sh`
- `python3 -m json.tool config/ci-checks.json >/dev/null`

## Validation Evidence
All commands exited 0 with zero duplicate check IDs and zero dropped `paths` or `tests` entries.

## Rollback Plan
Revert this PR commit via `git revert`.

## Residual Risk
Low; union merge preserves every declared path and test.

## Hint Feedback
Merge `config/ci-checks.json` `checks[]` arrays by unique `id` rather than line-level 3-way merge.
