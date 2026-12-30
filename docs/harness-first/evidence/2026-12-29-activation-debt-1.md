# ACTIVATION-DEBT-1

## Objective

Restore the nine overdue activation manifest updates and archive the pixel spinner generator from fbe2d1515.

## Workflow/Session IDs

ACTIVATION-DEBT-1 · codex-20261229-154111-617bmm

## Delegation Decision

The delegate restored the supplied diff and ran the scoped checks. The orchestrator owns integration.

## Commands Executed

```bash
git diff --binary 9474d8a72 fbe2d1515 | git apply --index
bash scripts/governance/tier0.d/check-activation-manifest.sh
bash scripts/governance/tier0.d/check-active-wiring.sh
bash scripts/governance/tier0.d/check-sterility-leak-guard.sh --pre-commit
git add -f -- config/activation-manifest.json .agent/archive/20261229-generate-ouros-pixel-spinner.py docs/harness-first/evidence/2026-12-29-activation-debt-1.md
git diff --cached --check
```

## Validation Evidence

```text
[activation-manifest] deferred: Private factory CI runner for Ouroboros (2026-12-09)
[activation-manifest] deferred: operator steering queue (aq-agent-send -> control_channel -> agent_executor) (2026-11-27)
[activation-manifest] deferred: cross-lane live steering (codex, gemini, claude and direct-lane tasks) (2026-11-27)
[activation-manifest] deferred: durable runtime (idempotent effect ledger, aq-durable) (2026-10-28)
[activation-manifest] deferred: RSI convene expert rounds (Codex, Gemini, local design-only seats) (2026-11-06)
[activation-manifest] deferred: verified zstd archiver and worktree retirement CLI (aq-archive, S8) (2026-11-27)
[activation-manifest] deferred: workflow-deviation receipt broker (aq-workflow-deviation client, workflowDeviationBroker socket) (2026-12-03)
[activation-manifest] deferred: llama router service (nix/modules/services/llama-router.nix) (2026-12-03)
[activation-manifest] deferred: aq-decide offline retraining timer (aqDecide.train.timer) (2026-12-03)
[activation-manifest] deferred: Declarative encrypted Restic backups (mySystem.backups.restic -> services.restic.backups.ouros-state) (2026-12-25)
[activation-manifest] deferred: Declarative opt-in multi-host cluster mesh & remote GPU burst (mySystem.cluster -> /etc/ouros/cluster-gpu-nodes.json, Tailscale, nix.buildMachines) (2026-12-25)
[activation-manifest] deferred: Opt-In Fleet GitOps & Attic Binary Cache Module (mySystem.fleet.atticCache + mySystem.fleet.cominGitOps) (2026-12-25)
[activation-manifest] deferred: Declarative Ouros NetWatch Tetragon egress & /proc audit module (mySystem.security.netwatch.enable) (2026-12-28)
[activation-manifest] deferred: Optional OpenSnitch eBPF per-process egress monitor (mySystem.security.netwatch.enableOpenSnitch) (2026-12-28)
[activation-manifest] deferred: Optional /proc hidepid=2 process-visibility hardening with tetragon proc group membership (mySystem.security.netwatch.hideProcPid) (2026-12-28)
[activation-manifest] unfinished (no production consumer): 7
[activation-manifest]   unfinished: cross-lane live steering (codex, gemini, claude and direct-lane tasks)
[activation-manifest]   unfinished: aq-activation-sign owner signer (store-installed, sudo password required)
[activation-manifest]   unfinished: aq-baseline measurement snapshots (experience-capture S-M1)
[activation-manifest]   unfinished: verified zstd archiver and worktree retirement CLI (aq-archive, S8)
[activation-manifest]   unfinished: workflow-deviation receipt broker (aq-workflow-deviation client, workflowDeviationBroker socket)
[activation-manifest]   unfinished: llama router service (nix/modules/services/llama-router.nix)
[activation-manifest]   unfinished: aq-decide offline retraining timer (aqDecide.train.timer)
[activation-manifest] 59 entries, 0 fail, 0 warn
```

```text
PASS [active-wiring]: 0 target(s) checked, all wired into active callers.
```

```text
[tier0.d/check-sterility-leak-guard] PASS
```

## Rollback Plan

Reverse the supplied diff to restore the prior manifest and generator location. Revert the evidence with the slice.

## Residual Risk

**Limitations/Follow-ups** — The staged wiring check covered zero targets. The unwired module `nix/modules/services/llama-router.nix` remains a separate follow-up.

## Hint Feedback

The manifest summary confirms the gate result. The unfinished entries identify outstanding activation work.
