# FIX-DASHBOARD-WARMUP-CACHE-1

## Objective

Reduce duplicate PM projections and retain expired failures during refresh with a 120-second failure TTL.

## Workflow/Session IDs

FIX-DASHBOARD-WARMUP-CACHE-1 / codex-20270101-110538-63q5u1 / codex-20270101-111750-hieg7t

## Delegation Decision

One delegated implementation slice with local validation.

## Commands Executed

- `python3 scripts/testing/test-dashboard-warmup-cache.py`
- `python3 scripts/testing/test-pm-mtime-cache-and-per-model-avail.py`
- `python3 scripts/testing/test-dashboard-layered-health-precedence.py`
- `python3 scripts/testing/test-sota-dev-tracker.py`
- `python3 -m py_compile dashboard/backend/api/routes/health.py dashboard/backend/api/routes/pm.py scripts/testing/test-dashboard-warmup-cache.py`
- `bash scripts/governance/tier0.d/check-ci-test-coverage.sh`
- `bash scripts/governance/tier0.d/check-activation-manifest.sh`
- `bash scripts/testing/check-harness-first-static-gates.sh`
- `bash scripts/governance/check-script-header-standards.sh --changed --base origin/main --head HEAD`
- `bash scripts/governance/tier0.d/check-contracts.sh --ci`

## Validation Evidence

### python3 scripts/testing/test-dashboard-warmup-cache.py

Exit 0

```text
...
----------------------------------------------------------------------
Ran 3 tests in 0.040s

OK
```

### python3 scripts/testing/test-pm-mtime-cache-and-per-model-avail.py

Exit 0

```text
....
----------------------------------------------------------------------
Ran 4 tests in 1.104s

OK
```

### python3 scripts/testing/test-dashboard-layered-health-precedence.py

Exit 0

```text
.
----------------------------------------------------------------------
Ran 1 test in 0.002s

OK
```

### python3 scripts/testing/test-sota-dev-tracker.py

Exit 0

```text
.........
----------------------------------------------------------------------
Ran 9 tests in 2.165s

OK
```

### python3 -m py_compile dashboard/backend/api/routes/health.py dashboard/backend/api/routes/pm.py scripts/testing/test-dashboard-warmup-cache.py

Exit 0

```text
```

### bash scripts/governance/tier0.d/check-ci-test-coverage.sh

Exit 0

```text
[tier0.d/check-ci-test-coverage] PASS (1073 tests: 990 declared, 83 exempt)
```

### bash scripts/governance/tier0.d/check-activation-manifest.sh

Exit 0

```text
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
```

## Rollback Plan

Revert the dashboard slice and its evidence together.

## Residual Risk

The concurrency test uses a mocked projection. Service ordering is checked statically.

## Hint Feedback

The existing fingerprint and persisted evidence tests supplied compatibility checks.
