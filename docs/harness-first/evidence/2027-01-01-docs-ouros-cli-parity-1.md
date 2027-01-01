## Objective
Migrate six CLI names across three user guides.

## Workflow/Session IDs
DOCS-OUROS-CLI-PARITY-1

## Delegation Decision
One documentation and regression slice.

## Commands Executed
Checked the wrapper loop in nix/modules/core/ouros-cli.nix and ran the commands below.

## Validation Evidence
```text
python3 -m py_compile scripts/testing/test-user-guide-ouros-cli-parity.py
exit 0
python3 scripts/testing/test-user-guide-ouros-cli-parity.py
PASS: three guides cover all six canonical commands without legacy names
exit 0
bash scripts/governance/tier0.d/check-ci-test-coverage.sh
[tier0.d/check-ci-test-coverage] PASS (1073 tests: 990 declared, 83 exempt)
exit 0
bash scripts/governance/tier0.d/check-activation-manifest.sh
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
bash scripts/testing/check-harness-first-static-gates.sh
==> /home/hyperd/Documents/ouros/.agents/delegation/worktrees/codex-20270101-124335-mps39c/scripts/testing/check-harness-first-runbook.sh
PASS: harness-first runbook contract validated
==> /home/hyperd/Documents/ouros/.agents/delegation/worktrees/codex-20270101-124335-mps39c/scripts/testing/check-harness-first-evidence-template.sh
PASS: harness-first evidence template contract validated
==> /home/hyperd/Documents/ouros/.agents/delegation/worktrees/codex-20270101-124335-mps39c/scripts/testing/check-harness-first-pr-evidence-gate.sh
PASS: no high-impact path changes; evidence file not required
PASS: harness-first static gates complete
exit 0
bash scripts/governance/check-script-header-standards.sh --changed --base origin/main --head HEAD
[script-header] PASS: header standards validated (1 files checked).
exit 0
bash scripts/governance/tier0.d/check-contracts.sh --ci
[tier0.d/check-contracts] PASS: contracts (29 decisions, 2 endpoints, 9 tools, 349 exceptions; base ratchet applied)
[tier0.d/check-contracts] PASS: boundaries (1579 files scanned, 709 calls within the dated baseline, 0 new violations)
exit 0
```

## Rollback Plan
Revert the slice commit.

## Residual Risk
The regression checks text. Shell completion depends on the installed environment.

## Hint Feedback
The wrapper loop maps tracker to aq-pm-tracker. The keyboard guide defines aq-status locally.
