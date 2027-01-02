# CI-RUNNER-DIET-1

## Objective
Reduce merge queue runner demand while preserving required checks.

## Workflow/Session IDs
CI-RUNNER-DIET-1

## Delegation Decision
One bounded CI implementation with independent review by the orchestrator.

## Commands Executed
- `python3 -m py_compile scripts/testing/test-ci-runner-diet.py`
- `python3 scripts/testing/test-ci-runner-diet.py`
- `bash scripts/governance/tier0.d/check-ci-manifest-coverage.sh`
- `bash scripts/governance/tier0.d/check-ci-test-coverage.sh`
- `bash scripts/governance/tier0.d/check-activation-manifest.sh`

## Validation Evidence
`python3 -m py_compile scripts/testing/test-ci-runner-diet.py` exited 0

```
```

`python3 scripts/testing/test-ci-runner-diet.py` exited 0

```
PASS: 5 workflows, 8 required jobs, 15 gated jobs, 3 PR filters
```

`bash scripts/governance/tier0.d/check-ci-manifest-coverage.sh` exited 0

```
[tier0.d/check-ci-manifest-coverage] PASS
```

`bash scripts/governance/tier0.d/check-ci-test-coverage.sh` exited 0

```
[tier0.d/check-ci-test-coverage] PASS (1073 tests: 990 declared, 83 exempt)
```

`bash scripts/governance/tier0.d/check-activation-manifest.sh` exited 0

```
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
Revert the slice commit to restore triggers and test registration.

## Residual Risk
Runner savings depend on matrix expansion and queue traffic. Live timing awaits a merge group.

## Hint Feedback
Trace needs before gating jobs. CLI Smoke Tests requires Validate Project Structure.
