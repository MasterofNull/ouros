## Objective
Fix live `ai-mcp-integrity-check.service` failure (`0 changed, 361 missing` after `nixos-rebuild switch` + `nix-gc`) by building `ai-mcp-source-baseline.sha256` declaratively in the Nix store from `${mcpServerDir}` per generation.

## Workflow/Session IDs
fix-mcp-integrity-declarative-1 / codex-20261231-165828-2alzn2

## Delegation Decision
Bounded live-dogfood slice dispatched to Codex (`gpt-6.2-sol`) covering:
- `config/ci-checks.json`
- `scripts/maintenance/aq-deploy-current`
- `scripts/maintenance/aq-update`
- `scripts/testing/test-aq-update.py`
- `scripts/testing/test-mcp-baseline-reseed.py`
- `nix/modules/services/mcp-servers.nix`
- `scripts/testing/check-mcp-integrity.sh`
- `scripts/testing/test-mcp-integrity-declarative.py`
- `docs/harness-first/evidence/2026-12-31-fix-mcp-integrity-declarative.md`

## Commands Executed
- `python3 scripts/testing/test-mcp-integrity-declarative.py`
- `bash -n scripts/testing/check-mcp-integrity.sh`
- `nix-instantiate --parse nix/modules/services/mcp-servers.nix >/dev/null`
- `scripts/governance/check-script-header-standards.sh --base origin/main --head HEAD`

## Validation Evidence
```text
Nix baseline checks passed
[mcp-integrity] PASS — all 1 source files match baseline
[mcp-integrity] ALERT: 1 changed, 0 missing
[mcp-integrity] ALERT: 0 changed, 1 missing
[script-header] PASS: header standards validated (1 files checked).
```

## Rollback Plan
Revert this PR commit via `git revert` or boot prior NixOS generation.

## Residual Risk
Full live verification occurs on the next `nixos-rebuild switch`.

## Hint Feedback
Never store Nix store path checksums in a mutable `/var/lib` baseline file; derive them in the Nix store from the exact `${mcpServerDir}` input so every generation is self-consistent and GC-proof.

## R2 verification on 1ec63a97a

### test-mcp-integrity-declarative.py

~~~text
Nix baseline checks passed
[mcp-integrity] PASS — all 1 source files match baseline
[mcp-integrity] ALERT: 1 changed, 0 missing — wrote /tmp/tmp5y448ivz/alerts/mcp-integrity-20261231-172001.json
[mcp-integrity] ALERT: 0 changed, 1 missing — wrote /tmp/tmp5y448ivz/alerts/mcp-integrity-20261231-172001.json
~~~

### test-mcp-baseline-reseed.py

~~~text
test_audit_failure_preserves_baseline (__main__.BaselineReseedTests.test_audit_failure_preserves_baseline) ... ok
test_default_audit_location_and_escaped_paths (__main__.BaselineReseedTests.test_default_audit_location_and_escaped_paths) ... ok
test_deploy_block_with_stubbed_commands (__main__.BaselineReseedTests.test_deploy_block_with_stubbed_commands) ... ok
test_deploy_guard_order_and_dry_run (__main__.BaselineReseedTests.test_deploy_guard_order_and_dry_run) ... ok
test_empty_refusal_preserves_baseline_and_audit (__main__.BaselineReseedTests.test_empty_refusal_preserves_baseline_and_audit) ... ok
test_first_seed_and_exact_diff (__main__.BaselineReseedTests.test_first_seed_and_exact_diff) ... ok

----------------------------------------------------------------------
Ran 6 tests in 1.313s

OK
~~~
 
## R4 verification on 1cc982138 with fixture changes

### python3 scripts/testing/test-aq-update.py (exit 0)

```text
PASS t_aq_land_call_matches_real_cli
PASS t_bad_flag_combinations_rejected
PASS t_baseline_refresh_failure_is_reported_recorded_and_resumable
PASS t_baseline_runs_through_sudo
PASS t_daily_alias_pair_dry_run_and_bad_combinations
PASS t_daily_no_change_refresh_prepares_nothing
PASS t_daily_refreshed_lock_without_repo_delta_ends_ready
PASS t_daily_survives_interrupt_and_resume
PASS t_declarative_baseline_starts_integrity_check
PASS t_delta_runs_stages_in_order
PASS t_deploy_after_manual_deploy_runs_only_baseline_and_validate
PASS t_deploy_asks_sudo_once_up_front
PASS t_deploy_dry_run_changes_nothing
PASS t_deploy_qa_failure_retries_qa_without_rebuild
PASS t_deploy_refuses_when_checkout_moved_from_prepared_revision
PASS t_deploy_refuses_without_prepared_revision
PASS t_deploy_sudo_credential_failure_deploys_nothing
PASS t_dirty_checkout_refused
PASS t_dirty_deployed_revision_prepares_full_deploy
PASS t_dry_run_changes_nothing
PASS t_dry_run_still_fails_on_missing_aq_land
PASS t_garbage_deployed_revision_still_fails
PASS t_main_moves_after_verify_no_lock_change
PASS t_main_moves_during_landing
PASS t_main_moving_after_prepare_still_deploys_the_verified_revision
PASS t_missing_aq_land_fails_before_any_nix_work
PASS t_no_delta_syncs_without_flake_update_or_deploy
PASS t_prepare_prints_one_ready_line_and_records_it
PASS t_resume_after_kill_in_baseline
PASS t_resume_after_kill_in_check
PASS t_resume_after_kill_in_deploy_after
PASS t_resume_after_kill_in_deploy_before
PASS t_resume_after_kill_in_land
PASS t_resume_after_kill_in_sync
PASS t_resume_after_kill_in_update
PASS t_resume_after_kill_in_validate
PASS t_resume_after_prepare_never_deploys
PASS t_same_second_run_does_not_inherit_a_finished_run
PASS t_trail_and_state_preserved_across_sync
PASS t_unknown_deployed_revision_fails
PASS t_unlockable_input_blocks_with_name
PASS t_unlocked_node_blocks_with_name
42/42 passed (SKIP counts as passed; see SKIP lines)
```

### python3 scripts/testing/test-mcp-integrity-declarative.py (exit 0)

```text
Nix baseline checks passed
[mcp-integrity] PASS — all 1 source files match baseline
[mcp-integrity] ALERT: 1 changed, 0 missing — wrote /tmp/tmpzey76t2b/alerts/mcp-integrity-20261231-174434.json
[mcp-integrity] ALERT: 0 changed, 1 missing — wrote /tmp/tmpzey76t2b/alerts/mcp-integrity-20261231-174434.json
```
