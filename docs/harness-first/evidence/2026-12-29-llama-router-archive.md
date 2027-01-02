# Llama router archive

## Objective
Archive the unimported module and remove its deferred manifest entry.

## Workflow/Session IDs
Delegated archive slice, 2026-12-29.

## Delegation Decision
The delegate owns the archive and manifest edits. The orchestrator owns integration.

## Commands Executed
```sh
rg "llama-router" nix/
git mv nix/modules/services/llama-router.nix .agent/archive/20261229-llama-router.nix
bash scripts/governance/tier0.d/check-activation-manifest.sh
bash scripts/governance/tier0.d/check-active-wiring.sh
bash scripts/governance/tier0.d/check-active-wiring.sh --audit-all
bash scripts/governance/tier0.d/check-sterility-leak-guard.sh --pre-commit
```

## Validation Evidence
Only the module itself matched the Nix search. The full audit failed on the spinner generator.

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
[activation-manifest] WARN: cross-lane live steering (codex, gemini, claude and direct-lane tasks): unfinished review_by 2026-12-11 has passed
[activation-manifest] WARN: durable runtime (idempotent effect ledger, aq-durable): unfinished review_by 2026-12-11 has passed
[activation-manifest] WARN: activation signing provisioning (aq-activation-sign signer, aq-activation-keygen oneshot, aq-activation-deployment-id oneshot, /etc/aq-activation inputs): unfinished review_by 2026-12-17 has passed
[activation-manifest] WARN: aq-activation-sign owner signer (store-installed, sudo password required): unfinished review_by 2026-12-17 has passed
[activation-manifest] WARN: aq-baseline measurement snapshots (experience-capture S-M1): unfinished review_by 2026-12-17 has passed
[activation-manifest] WARN: verified zstd archiver and worktree retirement CLI (aq-archive, S8): unfinished review_by 2026-12-11 has passed
[activation-manifest] WARN: workflow-deviation receipt broker (aq-workflow-deviation client, workflowDeviationBroker socket): unfinished review_by 2026-12-17 has passed
[activation-manifest] WARN: aq-decide offline retraining timer (aqDecide.train.timer): unfinished review_by 2026-12-17 has passed
[activation-manifest] unfinished (no production consumer): 6
[activation-manifest]   unfinished: cross-lane live steering (codex, gemini, claude and direct-lane tasks)
[activation-manifest]   unfinished: aq-activation-sign owner signer (store-installed, sudo password required)
[activation-manifest]   unfinished: aq-baseline measurement snapshots (experience-capture S-M1)
[activation-manifest]   unfinished: verified zstd archiver and worktree retirement CLI (aq-archive, S8)
[activation-manifest]   unfinished: workflow-deviation receipt broker (aq-workflow-deviation client, workflowDeviationBroker socket)
[activation-manifest]   unfinished: aq-decide offline retraining timer (aqDecide.train.timer)
[activation-manifest] 58 entries, 0 fail, 8 warn
```

```text
$ bash scripts/governance/tier0.d/check-active-wiring.sh
PASS [active-wiring]: 0 target(s) checked, all wired into active callers.
```

```text
$ bash scripts/governance/tier0.d/check-active-wiring.sh --audit-all
FAIL [active-wiring]: scripts/system/generate-ouros-pixel-spinner.py has 0 non-test active caller references (Rule 23: wire into an active caller/workflow before committing).
check-active-wiring: 1 unwired file(s) out of 78 checked.
```

```text
$ bash scripts/governance/tier0.d/check-sterility-leak-guard.sh --pre-commit
[tier0.d/check-sterility-leak-guard] PASS
```

## Rollback Plan
Reverse the archive move and restore the removed manifest entry from the parent revision.

## Residual Risk
The spinner generator requires separate review before the full audit can pass.

## Hint Feedback
Run the full audit alongside the staged check to cover unchanged files.
