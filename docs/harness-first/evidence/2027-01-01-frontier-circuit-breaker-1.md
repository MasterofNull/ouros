## Objective

Preserve six infrastructure refunds while accounting for tokens. Check admission before daily reservation and reset incident accounting on approved requeue.

## Workflow/Session IDs

FRONTIER-CIRCUIT-BREAKER-1 / codex-20270101-033235-pfoham

## Delegation Decision

Both dispatch tests skipped execution on the host lane cooldown. They shared a breaker file through the module-level incident directory. Each test now uses its own incident and delegation directories. Dispatch explicitly records refunds as attempt, matching the existing helper behavior.

## Commands Executed

- python3 scripts/testing/test-rsi-circuit-breaker.py
- python3 scripts/testing/test-rsi-requeue.py
- bash scripts/governance/tier0.d/check-ci-test-coverage.sh
- bash scripts/governance/tier0.d/check-activation-manifest.sh
- bash scripts/governance/tier0.d/check-contracts.sh --ci

## Validation Evidence

The dispatch regression checks that the state flock is available during the single queue merge and reloads the stalled row from disk. Admission collects rejected rows under the state lock. Dispatch merges them after release to avoid reversing queue and state lock order. Circuit checks and requeue resets handle StateDirError as a runtime failure.

Pre-commit outputs

```text
$ python3 scripts/testing/test-rsi-circuit-breaker.py
........
----------------------------------------------------------------------
Ran 8 tests in 0.102s

OK
Exit 0
```

```text
$ python3 scripts/testing/test-rsi-requeue.py
....
----------------------------------------------------------------------
Ran 4 tests in 0.093s

OK
Exit 0
```

```text
$ bash scripts/governance/tier0.d/check-ci-test-coverage.sh
[tier0.d/check-ci-test-coverage] PASS (1072 tests: 989 declared, 83 exempt)
Exit 0
```

```text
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
Exit 0
```

```text
$ bash scripts/governance/tier0.d/check-contracts.sh --ci
[tier0.d/check-contracts] PASS: contracts (29 decisions, 2 endpoints, 9 tools, 349 exceptions; base ratchet applied)
[tier0.d/check-contracts] PASS: boundaries (1580 files scanned, 709 calls within the dated baseline, 0 new violations)
Exit 0
```

## Rollback Plan

Revert the follow-up commit.

## Residual Risk

Dispatch warns and proceeds when breaker state or configuration is invalid. Requeue skips incidents whose reset fails.

## Hint Feedback

Isolate both PRSI_INCIDENTS_FILE and AQ_DELEGATION_DIR for dispatch tests.
