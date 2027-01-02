# UX-NOTIFICATION-CARD-EXPAND-1

## Objective

Expand notification and alert cards by click or keyboard and retain longer notification text.

## Workflow/Session IDs

Issue #1269, session codex-20270102-111842-iauj6v.

## Delegation Decision

The headless Codex slice covers the parser, Home Manager HUD module, dashboard and regression checks. The orchestrator owns integration review.

## Commands Executed

- `python3 scripts/testing/test-notification-card-expand.py`
- `nix-instantiate --parse` on the Home Manager HUD module
- `node --check assets/dashboard.js`
- `python3 -m py_compile` on the tap and regression suite
- `git diff --check`
- `./scripts/governance/ouros-preflight --json`

## Validation Evidence

The regression suite reported `Ran 3 tests in 0.871s` and `OK`. The tap wrote a notification to temporary history and telemetry loaded its full title and body. The suite checked 512-character titles, 4096-character bodies, HUD wiring and dashboard click, keyboard and refresh behavior. Syntax and diff checks exited 0.

Live HUD activation was deferred on 2027-01-02. Verify expansion, keyboard controls and unread borders on the next batched host switch.

Preflight returned

```json
{"ok": true, "checks": {"activation-manifest": [], "ci-coverage": [], "nix-format": [], "install-order": [], "workflow-groups": [], "evidence": [], "script-headers": []}}
```

## Rollback Plan

Revert the issue commit and redeploy the previous HUD, notification tap and dashboard. Existing history keeps its original field names.

## Residual Risk

Live QuickShell rendering, clipboard tools and browser interaction remain unverified. Historical truncation cannot be reversed. Dashboard details depend on the alert payload.

## Hint Feedback

The notification hint suggested clarifying scope. The issue already specified the affected surfaces and checks.
