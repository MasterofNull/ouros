# Developer CLI consolidation

## Objective
Promote four ouros commands while preserving legacy imports and research event IDs.
## Workflow/Session IDs
codex-20270101-033030-098v7h
## Delegation Decision
One delegated compatibility slice.
## Commands Executed
Cherry-picked 1574c8f8a3f567b6fa91cb74f7b52203e77cbc06 and ran the commands below.
## Validation Evidence
```
$ python3 scripts/testing/test-aq-research-v2.py
.......
----------------------------------------------------------------------
Ran 7 tests in 2.844s

OK
$ python3 scripts/testing/test-top10-inference-research.py
test_distill_github_query_prioritizes_technical_nouns (__main__.TestTop10InferenceAndResearch.test_distill_github_query_prioritizes_technical_nouns) ... ok
test_existing_regression_suites (__main__.TestTop10InferenceAndResearch.test_existing_regression_suites) ... ok
test_fetch_github_prior_art_expands_on_zero_results (__main__.TestTop10InferenceAndResearch.test_fetch_github_prior_art_expands_on_zero_results) ... ok
test_live_cli_prior_art_github_fallback (__main__.TestTop10InferenceAndResearch.test_live_cli_prior_art_github_fallback) ... ok
test_slot_save_path_supported_and_wired_in_ai_stack_nix (__main__.TestTop10InferenceAndResearch.test_slot_save_path_supported_and_wired_in_ai_stack_nix) ... ok

----------------------------------------------------------------------
Ran 5 tests in 16.248s

OK
$ python3 scripts/testing/test-consol-ai-dev.py
.
----------------------------------------------------------------------
Ran 1 test in 0.002s

OK
$ python3 scripts/testing/test-aq-usage-logging.py
PASS: aq-* usage logging (hooks, schema, no arg values, kill switch, non-fatal, coverage, audit preference)
$ bash scripts/governance/tier0.d/check-ci-test-coverage.sh
[tier0.d/check-ci-test-coverage] PASS (1072 tests: 989 declared, 83 exempt)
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
$ bash scripts/governance/tier0.d/check-contracts.sh --ci
[tier0.d/check-contracts] PASS: contracts (29 decisions, 2 endpoints, 9 tools, 349 exceptions; base ratchet applied)
[tier0.d/check-contracts] PASS: boundaries (1583 files scanned, 709 calls within the dated baseline, 0 new violations)

```
## Rollback Plan
Revert the consolidation commit.
## Residual Risk
Packaged aliases require deployment verification.
## Hint Feedback
Run import tests with mocked connectors to verify shared globals.
