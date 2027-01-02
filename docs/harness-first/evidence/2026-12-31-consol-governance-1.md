# Governance CLI consolidation

## Objective

Promote guard-fast and package-freeze with aq-* shims. Route ouros-gate-checkout to the shared scripts/ai/aq-gate-checkout through runpy and retain the existing governance symlink and boundary exception.

## Workflow/Session IDs

CONSOL-GOVERNANCE-1, Phase 1 Slice 7, R5 codex-20270101-011140-5his8e.

## Delegation Decision

The headless delegate handled migration and targeted checks. The orchestrator owns review and integration.

## Commands Executed

Applied the R4 diff from codex-20270101-004946-dbkw15 excluding checkout and boundary changes. The commands below include all R5 checks. Nix parse output is omitted.

## Validation Evidence

The contracts scan reported zero new violations and zero stale warnings.

```text
$ python3 scripts/testing/test-consol-governance.py
....
----------------------------------------------------------------------
Ran 4 tests in 0.026s

OK
exit 0
$ python3 scripts/testing/test-package-freeze.py
[PASS] clean freeze exits 0
[PASS] freeze prints 64-hex root
[PASS] sidecar written
[PASS] verify after freeze exits 0
[PASS] re-freeze exits 0
[PASS] re-freeze root identical
[PASS] drift verify exits 2
[PASS] drift names subject
[PASS] freeze after drift exits 0
[PASS] healed root differs
[PASS] sidecar mismatch verify exits 2
[PASS] missing subject freeze exits 3
[PASS] missing subject named
[PASS] missing subject verify exits 2

ALL PASS
exit 0
$ python3 scripts/testing/test-rsi-guard-synthesis.py
PASS: test_guard_fast_clean_and_poisoned
PASS: test_aq_rsi_help_and_synthesize_guard
PASS: test_auto_archive_before_cap
ALL TESTS PASSED
exit 0
$ bash scripts/governance/tier0.d/check-contracts.sh --ci
[tier0.d/check-contracts] PASS: contracts (29 decisions, 2 endpoints, 9 tools, 349 exceptions; base ratchet applied)
[tier0.d/check-contracts] PASS: boundaries (1579 files scanned, 709 calls within the dated baseline, 0 new violations)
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
$ nix-instantiate --parse nix/modules/core/ouros-cli.nix
exit 0
$ bash scripts/governance/repo-structure-lint.sh
[repo-structure] PASS: structure policy checks passed (all).
exit 0
$ python3 -m py_compile scripts/testing/test-{consol-governance,package-freeze,rsi-guard-synthesis}.py scripts/governance/{ouros-{gate-checkout,guard-fast,package-freeze},aq-{guard-fast,package-freeze}}
exit 0
```

## Rollback Plan

Restore the original two scripts from the baseline. Revert the test paths, fixture change and tests-aq registration together. Archive the new files.

## Residual Risk

The delegation test intercepts runpy. Live gate contention and the full CI group remain unverified. The findings ledger returned EROFS and the approval request failed.

## Hint Feedback

The existing checkout symlink identifies the shared implementation. The regression test verifies its target and the new launcher’s runpy arguments.
