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
......self-test passed
..
----------------------------------------------------------------------
Ran 8 tests in 1.068s

OK
exit 0
$ nix-instantiate --parse nix/modules/services/ouros-watchd.nix >/dev/null
exit 0
$ bash scripts/governance/tier0.d/check-ci-test-coverage.sh
[tier0.d/check-ci-test-coverage] PASS (1072 tests: 989 declared, 83 exempt)
exit 0
$ bash scripts/governance/tier0.d/check-activation-manifest.sh
[activation-manifest] deferred: Private factory CI runner for Ouroboros (2026-12-09)
[activation-manifest] deferred: operator steering queue (aq-agent-send -> control_channel -> agent_executor) (2026-11-27)
[activation-manifest] deferred: cross-lane live steering (codex, gemini, claude and direct-lane tasks) (2026-11-27)
[activation-manifest] deferred: durable runtime (idempotent effect ledger, aq-durable) (2026-10-28)
[activation-manifest] deferred: RSI convene expert rounds (Codex, Gemini, local design-only seats) (2026-11-06)
[activation-manifest] deferred: verified zstd archiver and worktree retirement CLI (aq-archive, S8) (2026-11-27)
[activation-manifest] deferred: workflow-deviation receipt broker (aq-workflow-deviation client, workflowDeviationBroker socket) (2026-12-03)
[activation-manifest] deferred: aq-decide offline retraining timer (aqDecide.train.timer) (2026-12-03)
[activation-manifest] deferred: Declarative encrypted Restic backups (mySystem.backups.restic -> services.restic.backups.ouros-state) (2026-12-25)
[activation-manifest] deferred: Declarative opt-in multi-host cluster mesh & remote GPU burst (mySystem.cluster -> /etc/ouros/cluster-gpu-nodes.json, Tailscale, nix.buildMachines) (2026-12-25)
[activation-manifest] deferred: Opt-In Fleet GitOps & Attic Binary Cache Module (mySystem.fleet.atticCache + mySystem.fleet.cominGitOps) (2026-12-25)
[activation-manifest] deferred: Declarative Ouros NetWatch Tetragon egress & /proc audit module (mySystem.security.netwatch.enable) (2026-12-28)
[activation-manifest] deferred: Optional OpenSnitch eBPF per-process egress monitor (mySystem.security.netwatch.enableOpenSnitch) (2026-12-28)
[activation-manifest] deferred: Optional /proc hidepid=2 process-visibility hardening with tetragon proc group membership (mySystem.security.netwatch.hideProcPid) (2026-12-28)
[activation-manifest] unfinished (no production consumer): 6
[activation-manifest]   unfinished: cross-lane live steering (codex, gemini, claude and direct-lane tasks)
[activation-manifest]   unfinished: aq-activation-sign owner signer (store-installed, sudo password required)
[activation-manifest]   unfinished: aq-baseline measurement snapshots (experience-capture S-M1)
[activation-manifest]   unfinished: verified zstd archiver and worktree retirement CLI (aq-archive, S8)
[activation-manifest]   unfinished: workflow-deviation receipt broker (aq-workflow-deviation client, workflowDeviationBroker socket)
[activation-manifest]   unfinished: aq-decide offline retraining timer (aqDecide.train.timer)
[activation-manifest] 58 entries, 0 fail, 0 warn
exit 0
$ bash scripts/governance/tier0.d/check-contracts.sh --ci
[tier0.d/check-contracts] PASS: contracts (29 decisions, 2 endpoints, 9 tools, 349 exceptions; base ratchet applied)
[tier0.d/check-contracts] PASS: boundaries (1579 files scanned, 709 calls within the dated baseline, 0 new violations)
exit 0
$ bash scripts/governance/repo-structure-lint.sh
[repo-structure] PASS: structure policy checks passed (all).
exit 0
$ bash scripts/governance/check-script-header-standards.sh
[script-header] PASS: no target scripts to validate.
exit 0
$ python3 -m py_compile scripts/ai/ouros-event-watchd scripts/testing/test-ouros-event-watchd.py
exit 0
```

## Verification

The tests exercise JSON severity counts, repeated totals, decreases and renewed increases, and forwarding twice. Nix checks cover module syntax and configuration strings. The header checker selected no scripts.

## Rollback Plan

Keep both watchd options disabled and retain the legacy timers. Preserve the pending log and cursor for inspection.

## Residual Risk

Phase 2 activation is deferred to owner review by 2027-01-31. Live systemd permissions, store build and sensor execution remain unverified. The forwarder polls every minute and assumes an append-only log and existing queue directory.

## Hint Feedback

Dry-run still reads state and can push alerts. Override both directories before starting the monitor.
