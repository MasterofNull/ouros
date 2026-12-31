## Objective
Add `.github/workflows/codeql.yml` (CodeQL Advanced Setup for `actions`, `javascript-typescript`, `python`, and `rust`) with `push`, `pull_request`, `merge_group`, and weekly `schedule` triggers so GitHub emits `Analyze (python)` and full 4-language CodeQL coverage on both PRs and `merge_group` once required status checks are restored on Ruleset `28629929`.

## Workflow/Session IDs
ci-codeql-merge-queue-1 / codex-20261231-151819-dd6sk7

## Delegation Decision
Bounded slice covering four owned paths:
- `.github/workflows/codeql.yml`
- `scripts/testing/test-codeql-workflow.py`
- `config/ci-checks.json`
- `docs/harness-first/evidence/2026-12-31-ci-codeql-merge-queue.md`

## Commands Executed
- `python3 -m py_compile scripts/testing/test-codeql-workflow.py`
- `python3 scripts/testing/test-codeql-workflow.py`
- `bash scripts/governance/tier0.d/check-ci-manifest-coverage.sh`
- `bash scripts/governance/tier0.d/check-ci-test-coverage.sh`

## Validation Evidence
All commands exited 0.
- Full 4-language matrix `[actions, javascript-typescript, python, rust]` matches prior Default Setup coverage (`code-scanning/analyses` through 2026-12-30).
- All 3 actions pinned to full 40-char commit SHAs (`actions/checkout` v7.0.1 and `github/codeql-action/{init,analyze}` v4 `915412ff23e8b7659517e607487dbeae018f2934` matching `security.yml` and `gitleaks.yml`).

```text
$ python3 scripts/testing/test-codeql-workflow.py
PASS: CodeQL triggers, Python check name, permissions and three SHA pins
```

## Rollback Plan
Revert this PR commit via `git revert` (and restore Default Setup if desired).

## Residual Risk
Live `merge_group` execution of `Analyze (python)` and the other 3 languages is verified on GitHub Actions upon merge; Ruleset `28629929` required checks are temporarily relaxed during the transition and will be re-enabled immediately after landing.

## Hint Feedback
Match existing Default Setup language matrix (`actions`, `javascript-typescript`, `python`, `rust`) and existing workflow `codeql-action` v4 SHA pins when migrating to Advanced Setup.
