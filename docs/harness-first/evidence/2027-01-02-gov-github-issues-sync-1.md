## Objective

Show open GitHub issues during startup and on demand in the dev tracker for GOV-GITHUB-ISSUES-SYNC-1, issue #1265.

## Workflow/Session IDs

Headless session codex-20270102-111221-jnjwt1 on 2027-01-02.

## Delegation Decision

The assigned Codex worker implemented the shared snapshot, CLI integration and CI drop-in. The orchestrator owns review and integration.

## Commands Executed

- `python3 scripts/testing/test-github-issues-sync.py`
- `python3 -m py_compile scripts/ai/lib/github_issues_sync.py scripts/ai/lib/dev_tracker.py scripts/ai/ouros-dev-tracker scripts/ai/ouros-prime scripts/testing/test-github-issues-sync.py`
- `./scripts/governance/ouros-preflight --json`
- `git diff --check`

## Validation Evidence

Seven tests passed, including REST filtering and CLI packaging. The live query returned eight trusted issues, including #1273, #1269 and #1268. Preflight passed all seven checks.

2027-01-02 — Deferred aq-loop --from-backlog integration to the tracked follow-up.

```text
.......
----------------------------------------------------------------------
Ran 7 tests in 3.424s

OK
```

Python compilation and diff checks produced no diagnostics. Preflight returned

```json
{"ok": true, "checks": {"activation-manifest": [], "ci-coverage": [], "nix-format": [], "install-order": [], "workflow-groups": [], "evidence": [], "script-headers": []}}
```

The optional scripts/testing/test-dev-tracker.py was absent. The findings ledger write failed with Errno 30 on a read-only filesystem and the approval request failed.

## Rollback Plan

Revert the integrated slice together with its CI drop-in. The local snapshot can be retained for later use.

## Residual Risk

The query covers the first 100 open entries. A smaller successful request replaces the previous snapshot. Cached results may be stale and carry the original fetch time and failure reason.

## Hint Feedback

Use OUROS_OFFLINE=1 to avoid GitHub calls. Prime fetches 25 issues and displays ten with a one-second timeout. The tracker supports gh-issues and the --include-github option on ready and status.
