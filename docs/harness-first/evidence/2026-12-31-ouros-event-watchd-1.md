# OuROS event watchd R5

## Objective

Isolate shadow monitoring and forward new alerts under the operator account.

## Scope

R4 module import and tests-aq registration retained. The service hashes the store MCP tree. npm uses OUROS_REPO_ROOT and the private report directory. Defense uses dry-run with separate state and attention directories.

## Workflow/Session IDs

OUROS-EVENT-WATCHD-1 R5, codex-20270101-023913-5ybbs0.

## Delegation Decision

Headless implementation with independent review and integration assigned to the orchestrator.

## Commands Executed

The validation transcript lists each command and exit code.

## Validation Evidence

```text
$ python3 scripts/testing/test-ouros-event-watchd.py
.......self-test passed
...
----------------------------------------------------------------------
Ran 10 tests in 1.224s

OK
exit 0
$ nix-instantiate --parse nix/modules/services/ouros-watchd.nix >/dev/null
exit 0
$ ./scripts/governance/ouros-preflight --json
{"ok": true, "checks": {"activation-manifest": [], "ci-coverage": [], "nix-format": [], "install-order": [], "workflow-groups": [], "evidence": [], "script-headers": []}}
exit 0
$ python3 -m py_compile scripts/ai/ouros-event-watchd scripts/testing/test-ouros-event-watchd.py
exit 0
```

## Verification

The tests exercise JSON severity counts, equal-count canary replacements, external and loopback-only tarpit connections, ban increases and independent forwarding cursors. Nix checks cover module syntax and configuration strings. The hourly unit uses ai-audit with CAP_SYS_PTRACE and the Nix store source.

## Rollback Plan

Keep both watchd options disabled and retain the legacy timers. Preserve the pending log and cursor for inspection.

## Residual Risk

Phase 2 activation is deferred to owner review by 2027-01-31. Live systemd permissions, store build and sensor execution remain unverified. The forwarder polls every minute and assumes an append-only log and existing queue directory.

## Hint Feedback

Dry-run still reads state and can push alerts. Override both directories before starting the monitor.
