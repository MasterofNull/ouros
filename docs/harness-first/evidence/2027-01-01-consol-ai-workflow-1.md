## Objective
Promote four workflow commands while preserving existing callers.

## Workflow/Session IDs
CONSOL-AI-WORKFLOW-1

## Delegation Decision
One bounded implementation slice with separate integration review.

## Commands Executed

- `python3 scripts/testing/test-consol-ai-workflow.py`
- `python3 scripts/testing/test-aq-context-packet.py`
- `python3 scripts/testing/test-causal-context-packet.py`
- `python3 scripts/testing/test-aq-replay-run.py`
- `python3 scripts/testing/test-temporal-and-trajectories.py`
- `python3 scripts/testing/test-aq-skip-check-and-context-quotas.py`
- `python3 scripts/testing/test-aq-usage-logging.py`
- `bash scripts/testing/check-harness-first-static-gates.sh`
- `bash scripts/governance/check-script-header-standards.sh --changed --base origin/main --head HEAD`
- `bash scripts/governance/tier0.d/check-activation-manifest.sh`
- `bash scripts/governance/tier0.d/check-contracts.sh --ci`

## Validation Evidence

### python3 scripts/testing/test-consol-ai-workflow.py (exit 0)

````text
PASS context-packet
PASS temporal-run
PASS trajectory-collect
PASS replay-run

````

### python3 scripts/testing/test-aq-context-packet.py (exit 0)

````text
PASS scripts/ai/aq-graph-query:emit exit 0
PASS scripts/ai/aq-graph-query:emit under cap (97 est tokens)
PASS scripts/ai/aq-graph-query:emit byte-identical across runs
INFO scripts/ai/aq-graph-query:emit latency 87 ms / 105 ms
PASS scripts/ai/aq-graph-query:emit latency 87 ms < 3000 ms
PASS scripts/ai/lib/understand_graph.py:neighbors exit 0
PASS scripts/ai/lib/understand_graph.py:neighbors under cap (664 est tokens)
PASS scripts/ai/lib/understand_graph.py:neighbors byte-identical across runs
INFO scripts/ai/lib/understand_graph.py:neighbors latency 92 ms / 88 ms
PASS scripts/ai/lib/understand_graph.py:neighbors latency 88 ms < 3000 ms
PASS scripts/testing/run-test-group.py:tree_state exit 0
PASS scripts/testing/run-test-group.py:tree_state under cap (329 est tokens)
PASS scripts/testing/run-test-group.py:tree_state byte-identical across runs
INFO scripts/testing/run-test-group.py:tree_state latency 81 ms / 80 ms
PASS scripts/testing/run-test-group.py:tree_state latency 80 ms < 3000 ms
PASS tiny cap degrades (degraded=true)
PASS degraded packet carries signatures only for targets
PASS target dropped -> nonzero exit
PASS unknown symbol -> nonzero exit

````

### python3 scripts/testing/test-causal-context-packet.py (exit 0)

````text
..........
----------------------------------------------------------------------
Ran 10 tests in 2.944s

OK

````

### python3 scripts/testing/test-aq-replay-run.py (exit 0)

````text
.....
----------------------------------------------------------------------
Ran 5 tests in 0.510s

OK

````

### python3 scripts/testing/test-temporal-and-trajectories.py (exit 0)

````text
........
----------------------------------------------------------------------
Ran 8 tests in 0.749s

OK

````

### python3 scripts/testing/test-aq-skip-check-and-context-quotas.py (exit 0)

````text

````

### python3 scripts/testing/test-aq-usage-logging.py (exit 0)

````text
PASS: aq-* usage logging (hooks, schema, no arg values, kill switch, non-fatal, coverage, audit preference)

````

### bash scripts/testing/check-harness-first-static-gates.sh (exit 0)

````text
==> /home/hyperd/Documents/ouros/.agents/delegation/worktrees/codex-20270101-052501-9pve48/scripts/testing/check-harness-first-runbook.sh
PASS: harness-first runbook contract validated
==> /home/hyperd/Documents/ouros/.agents/delegation/worktrees/codex-20270101-052501-9pve48/scripts/testing/check-harness-first-evidence-template.sh
PASS: harness-first evidence template contract validated
==> /home/hyperd/Documents/ouros/.agents/delegation/worktrees/codex-20270101-052501-9pve48/scripts/testing/check-harness-first-pr-evidence-gate.sh
PASS: harness-first PR evidence gate satisfied (1 evidence file(s))
PASS: harness-first static gates complete

````

### bash scripts/governance/check-script-header-standards.sh --changed --base origin/main --head HEAD (exit 0)

````text
[script-header] PASS: header standards validated (1 files checked).

````

### bash scripts/governance/tier0.d/check-activation-manifest.sh (exit 0)

````text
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

````

### bash scripts/governance/tier0.d/check-contracts.sh --ci (exit 0)

````text
[tier0.d/check-contracts] PASS: contracts (29 decisions, 2 endpoints, 9 tools, 348 exceptions; base ratchet applied)
[tier0.d/check-contracts] PASS: boundaries (1583 files scanned, 708 calls within the dated baseline, 0 new violations)

````

## Rollback Plan
Revert the promotion as one change.

## Residual Risk
The test checks source wiring. Package deployment requires separate verification.

## Hint Feedback
Check consumer references against the spelling used by each caller.
