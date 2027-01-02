# Runtime CLI promotion

## Objective

Promote autonomy, flywheels, race and boot reconciliation to ouros commands while preserving aq entry points.

## Workflow/Session IDs

CONSOL-AI-RUNTIME-1 · codex-20270101-031703-vukly3

## Delegation Decision

The delegated slice covers the four commands, package wiring and CI. The orchestrator owns integration.

## Commands Executed

- python3 -m py_compile on the eight commands and regression test
- python3 scripts/testing/test-consol-ai-runtime.py
- bash scripts/governance/tier0.d/check-ci-test-coverage.sh
- bash scripts/governance/tier0.d/check-activation-manifest.sh
- bash scripts/governance/tier0.d/check-contracts.sh --ci

## Validation Evidence

#### `bash scripts/governance/tier0.d/check-opa-policy.sh` (exit 0)

```text
[tier0.d/check-opa-policy]
[tier0.d/check-opa-policy] [32m22 tests, 22 passed, 0 warnings, 0 failures, 0 exceptions[0m
[tier0.d/check-opa-policy] PASS: conftest policy verification succeeded
```

#### `python3 scripts/testing/test-fleet-installer-and-flywheels.py` (exit 0)

```text
test_alejandra_check (__main__.TestFleetInstallerAndFlywheels.test_alejandra_check) ... ok
test_flywheels_list_json (__main__.TestFleetInstallerAndFlywheels.test_flywheels_list_json) ... ok
test_flywheels_status_and_opa_gate_enforcement (__main__.TestFleetInstallerAndFlywheels.test_flywheels_status_and_opa_gate_enforcement) ... ok
test_install_remote_plan_json_and_safety_gate (__main__.TestFleetInstallerAndFlywheels.test_install_remote_plan_json_and_safety_gate) ... ok
test_nix_eval_fleet_gitops_extend_modules (__main__.TestFleetInstallerAndFlywheels.test_nix_eval_fleet_gitops_extend_modules) ... ok
test_wiring_and_permissions (__main__.TestFleetInstallerAndFlywheels.test_wiring_and_permissions) ... ok

----------------------------------------------------------------------
Ran 6 tests in 8.799s

OK
```

#### `python3 scripts/testing/test-consol-ai-runtime.py` (exit 0)

```text
.
----------------------------------------------------------------------
Ran 1 test in 0.841s

OK
```

#### `bash scripts/testing/check-harness-first-static-gates.sh` (exit 0)

```text
==> /home/hyperd/Documents/ouros/.agents/delegation/worktrees/codex-20270101-050812-t77rek/scripts/testing/check-harness-first-runbook.sh
PASS: harness-first runbook contract validated
==> /home/hyperd/Documents/ouros/.agents/delegation/worktrees/codex-20270101-050812-t77rek/scripts/testing/check-harness-first-evidence-template.sh
PASS: harness-first evidence template contract validated
==> /home/hyperd/Documents/ouros/.agents/delegation/worktrees/codex-20270101-050812-t77rek/scripts/testing/check-harness-first-pr-evidence-gate.sh
PASS: harness-first PR evidence gate satisfied (1 evidence file(s))
PASS: harness-first static gates complete
```

#### `bash scripts/governance/check-script-header-standards.sh --changed --base origin/main --head HEAD` (exit 0)

```text
[script-header] PASS: header standards validated (2 files checked).
```

#### `bash scripts/governance/tier0.d/check-activation-manifest.sh` (exit 0)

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

#### `bash scripts/governance/tier0.d/check-contracts.sh --ci` (exit 0)

```text
[tier0.d/check-contracts] PASS: contracts (29 decisions, 2 endpoints, 9 tools, 349 exceptions; base ratchet applied)
[tier0.d/check-contracts] PASS: boundaries (1583 files scanned, 709 calls within the dated baseline, 0 new violations)
```

## Rollback Plan

Revert the promotion commit and rebuild the CLI package.

## Residual Risk

The test checks Nix declarations and repository help output. Installed execution requires a package build.

## Hint Feedback

Check executable modes when replacing a moved script with a new shim.
