## Objective
Restore manifest shards 1 and 3.

## Workflow/Session IDs
FIX-MAIN-CI-SHARDS-1 / codex-20270101-165736-kb3056

## Delegation Decision
One delegated CI slice.

## Commands Executed
Commands and exit codes appear with their output below. Home paths use ~.

## Validation Evidence
```text
$ python3 scripts/testing/test-plans-index.py
test_check_fails_on_changed_status (__main__.CheckDriftTests.test_check_fails_on_changed_status) ... DRIFT detected: plans index differs from baseline
ok
test_check_ignores_generated_field (__main__.CheckDriftTests.test_check_ignores_generated_field) ... ok
test_check_passes_on_identical_baseline (__main__.CheckDriftTests.test_check_passes_on_identical_baseline) ... ok
test_explicit_classification_and_route_are_projected (__main__.ClassificationTests.test_explicit_classification_and_route_are_projected) ... ok
test_index_counts_unclassified_and_routes (__main__.ClassificationTests.test_index_counts_unclassified_and_routes) ... ok
test_missing_or_malformed_classification_is_visible (__main__.ClassificationTests.test_missing_or_malformed_classification_is_visible) ... ok
test_non_object_classification_is_queued_without_crashing (__main__.ClassificationTests.test_non_object_classification_is_queued_without_crashing) ... ok
test_index_twice_matches_except_generated (__main__.DeterminismTests.test_index_twice_matches_except_generated) ... ok
test_active_lifecycle_honored (__main__.LifecycleOverrideTests.test_active_lifecycle_honored) ... ok
test_complete_lifecycle_honored (__main__.LifecycleOverrideTests.test_complete_lifecycle_honored) ... ok
test_invalid_lifecycle_falls_through_to_projection (__main__.LifecycleOverrideTests.test_invalid_lifecycle_falls_through_to_projection) ... ok
test_retired_lifecycle_honored (__main__.LifecycleOverrideTests.test_retired_lifecycle_honored) ... ok
test_superseded_records_status_and_pointer (__main__.LifecycleOverrideTests.test_superseded_records_status_and_pointer) ... ok
test_boundary_90_days_is_active (__main__.RecencyHeuristicTests.test_boundary_90_days_is_active) ... ok
test_boundary_91_days_is_dormant (__main__.RecencyHeuristicTests.test_boundary_91_days_is_dormant) ... ok
test_no_date_is_dormant (__main__.RecencyHeuristicTests.test_no_date_is_dormant) ... ok
test_old_date_is_dormant (__main__.RecencyHeuristicTests.test_old_date_is_dormant) ... ok
test_recent_date_is_active_and_untracked (__main__.RecencyHeuristicTests.test_recent_date_is_active_and_untracked) ... ok
test_untracked_flag_true_without_tracker_json (__main__.RecencyHeuristicTests.test_untracked_flag_true_without_tracker_json) ... ok
test_render_contains_viz_cards_rows_and_no_external_refs (__main__.RenderHtmlTests.test_render_contains_viz_cards_rows_and_no_external_refs) ... ok
test_every_plan_dir_is_classified_or_has_explicit_reason (__main__.RepoReconciliationTests.test_every_plan_dir_is_classified_or_has_explicit_reason) ... FAIL
test_file_route_requires_the_file (__main__.RouteSourceTests.test_file_route_requires_the_file) ... ok
test_file_route_with_file_is_accepted (__main__.RouteSourceTests.test_file_route_with_file_is_accepted) ... ok
test_registry_route_is_not_file_checked (__main__.RouteSourceTests.test_registry_route_is_not_file_checked) ... ok
test_status_order_and_recency_within_group (__main__.SortingTests.test_status_order_and_recency_within_group) ... ok
test_all_done_rolls_up_to_done (__main__.TrackerRollupTests.test_all_done_rolls_up_to_done) ... ok
test_any_blocked_rolls_up_to_blocked (__main__.TrackerRollupTests.test_any_blocked_rolls_up_to_blocked) ... ok
test_mixed_statuses_roll_up_to_active (__main__.TrackerRollupTests.test_mixed_statuses_roll_up_to_active) ... ok
test_explicit_unresolved_record_keeps_reason_and_stays_queued (__main__.UnresolvedReasonTests.test_explicit_unresolved_record_keeps_reason_and_stays_queued) ... ok
test_unresolved_with_route_and_evidence_does_not_count_as_classified (__main__.UnresolvedReasonTests.test_unresolved_with_route_and_evidence_does_not_count_as_classified) ... ok
test_unresolved_without_reason_is_still_visible (__main__.UnresolvedReasonTests.test_unresolved_without_reason_is_still_visible) ... ok

======================================================================
FAIL: test_every_plan_dir_is_classified_or_has_explicit_reason (__main__.RepoReconciliationTests.test_every_plan_dir_is_classified_or_has_explicit_reason)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "~/Documents/ouros/.agents/delegation/worktrees/codex-20270101-165736-kb3056/scripts/testing/test-plans-index.py", line 233, in test_every_plan_dir_is_classified_or_has_explicit_reason
    self.assertTrue(p["classification_issue"].startswith("unresolved: "),
    ~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
                    f'{p["id"]}: {p["classification_issue"]}')
                    ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: False is not true : ouros-memory-vault-slim: missing .plan-classification.json

----------------------------------------------------------------------
Ran 31 tests in 4.184s

FAILED (failures=1)

exit 1
$ python3 scripts/testing/test-ci-test-coverage-gate.py
Traceback (most recent call last):
  File "~/Documents/ouros/.agents/delegation/worktrees/codex-20270101-165736-kb3056/scripts/testing/test-ci-test-coverage-gate.py", line 92, in <module>
    sys.exit(main())
             ~~~~^^
  File "~/Documents/ouros/.agents/delegation/worktrees/codex-20270101-165736-kb3056/scripts/testing/test-ci-test-coverage-gate.py", line 44, in main
    assert rc == 0, (rc, out)
           ^^^^^^^
AssertionError: (1, 'Traceback (most recent call last):\n  File "<stdin>", line 6, in <module>\n  File "~/Documents/ouros/.agents/delegation/worktrees/codex-20270101-165736-kb3056/scripts/governance/lib/ci_checks_loader.py", line 13, in load_merged_ci_checks\n    raise ValueError(f"duplicate check id: {check[\'id\']}")\nValueError: duplicate check id: x\n')

exit 1
$ python3 scripts/testing/test-plans-index.py
test_check_fails_on_changed_status (__main__.CheckDriftTests.test_check_fails_on_changed_status) ... DRIFT detected: plans index differs from baseline
ok
test_check_ignores_generated_field (__main__.CheckDriftTests.test_check_ignores_generated_field) ... ok
test_check_passes_on_identical_baseline (__main__.CheckDriftTests.test_check_passes_on_identical_baseline) ... ok
test_explicit_classification_and_route_are_projected (__main__.ClassificationTests.test_explicit_classification_and_route_are_projected) ... ok
test_index_counts_unclassified_and_routes (__main__.ClassificationTests.test_index_counts_unclassified_and_routes) ... ok
test_missing_or_malformed_classification_is_visible (__main__.ClassificationTests.test_missing_or_malformed_classification_is_visible) ... ok
test_non_object_classification_is_queued_without_crashing (__main__.ClassificationTests.test_non_object_classification_is_queued_without_crashing) ... ok
test_index_twice_matches_except_generated (__main__.DeterminismTests.test_index_twice_matches_except_generated) ... ok
test_active_lifecycle_honored (__main__.LifecycleOverrideTests.test_active_lifecycle_honored) ... ok
test_complete_lifecycle_honored (__main__.LifecycleOverrideTests.test_complete_lifecycle_honored) ... ok
test_invalid_lifecycle_falls_through_to_projection (__main__.LifecycleOverrideTests.test_invalid_lifecycle_falls_through_to_projection) ... ok
test_retired_lifecycle_honored (__main__.LifecycleOverrideTests.test_retired_lifecycle_honored) ... ok
test_superseded_records_status_and_pointer (__main__.LifecycleOverrideTests.test_superseded_records_status_and_pointer) ... ok
test_boundary_90_days_is_active (__main__.RecencyHeuristicTests.test_boundary_90_days_is_active) ... ok
test_boundary_91_days_is_dormant (__main__.RecencyHeuristicTests.test_boundary_91_days_is_dormant) ... ok
test_no_date_is_dormant (__main__.RecencyHeuristicTests.test_no_date_is_dormant) ... ok
test_old_date_is_dormant (__main__.RecencyHeuristicTests.test_old_date_is_dormant) ... ok
test_recent_date_is_active_and_untracked (__main__.RecencyHeuristicTests.test_recent_date_is_active_and_untracked) ... ok
test_untracked_flag_true_without_tracker_json (__main__.RecencyHeuristicTests.test_untracked_flag_true_without_tracker_json) ... ok
test_render_contains_viz_cards_rows_and_no_external_refs (__main__.RenderHtmlTests.test_render_contains_viz_cards_rows_and_no_external_refs) ... ok
test_every_plan_dir_is_classified_or_has_explicit_reason (__main__.RepoReconciliationTests.test_every_plan_dir_is_classified_or_has_explicit_reason) ... ok
test_file_route_requires_the_file (__main__.RouteSourceTests.test_file_route_requires_the_file) ... ok
test_file_route_with_file_is_accepted (__main__.RouteSourceTests.test_file_route_with_file_is_accepted) ... ok
test_registry_route_is_not_file_checked (__main__.RouteSourceTests.test_registry_route_is_not_file_checked) ... ok
test_status_order_and_recency_within_group (__main__.SortingTests.test_status_order_and_recency_within_group) ... ok
test_all_done_rolls_up_to_done (__main__.TrackerRollupTests.test_all_done_rolls_up_to_done) ... ok
test_any_blocked_rolls_up_to_blocked (__main__.TrackerRollupTests.test_any_blocked_rolls_up_to_blocked) ... ok
test_mixed_statuses_roll_up_to_active (__main__.TrackerRollupTests.test_mixed_statuses_roll_up_to_active) ... ok
test_explicit_unresolved_record_keeps_reason_and_stays_queued (__main__.UnresolvedReasonTests.test_explicit_unresolved_record_keeps_reason_and_stays_queued) ... ok
test_unresolved_with_route_and_evidence_does_not_count_as_classified (__main__.UnresolvedReasonTests.test_unresolved_with_route_and_evidence_does_not_count_as_classified) ... ok
test_unresolved_without_reason_is_still_visible (__main__.UnresolvedReasonTests.test_unresolved_without_reason_is_still_visible) ... ok

----------------------------------------------------------------------
Ran 31 tests in 2.724s

OK

exit 0
$ python3 scripts/testing/test-ci-test-coverage-gate.py
Traceback (most recent call last):
  File "~/Documents/ouros/.agents/delegation/worktrees/codex-20270101-165736-kb3056/scripts/testing/test-ci-test-coverage-gate.py", line 92, in <module>
    sys.exit(main())
             ~~~~^^
  File "~/Documents/ouros/.agents/delegation/worktrees/codex-20270101-165736-kb3056/scripts/testing/test-ci-test-coverage-gate.py", line 67, in main
    assert rc == 1 and "no workflow invokes" in out, (rc, out)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: (1, 'Traceback (most recent call last):\n  File "<stdin>", line 6, in <module>\n  File "~/Documents/ouros/.agents/delegation/worktrees/codex-20270101-165736-kb3056/scripts/governance/lib/ci_checks_loader.py", line 13, in load_merged_ci_checks\n    raise ValueError(f"duplicate check id: {check[\'id\']}")\nValueError: duplicate check id: x\n')

exit 1
$ python3 scripts/governance/ouros-preflight --json
{"ok": true, "checks": {"activation-manifest": [], "ci-coverage": [], "nix-format": [], "install-order": [], "workflow-groups": [], "evidence": [], "script-headers": []}}

exit 0
$ python3 scripts/testing/test-plans-index.py
test_check_fails_on_changed_status (__main__.CheckDriftTests.test_check_fails_on_changed_status) ... DRIFT detected: plans index differs from baseline
ok
test_check_ignores_generated_field (__main__.CheckDriftTests.test_check_ignores_generated_field) ... ok
test_check_passes_on_identical_baseline (__main__.CheckDriftTests.test_check_passes_on_identical_baseline) ... ok
test_explicit_classification_and_route_are_projected (__main__.ClassificationTests.test_explicit_classification_and_route_are_projected) ... ok
test_index_counts_unclassified_and_routes (__main__.ClassificationTests.test_index_counts_unclassified_and_routes) ... ok
test_missing_or_malformed_classification_is_visible (__main__.ClassificationTests.test_missing_or_malformed_classification_is_visible) ... ok
test_non_object_classification_is_queued_without_crashing (__main__.ClassificationTests.test_non_object_classification_is_queued_without_crashing) ... ok
test_index_twice_matches_except_generated (__main__.DeterminismTests.test_index_twice_matches_except_generated) ... ok
test_active_lifecycle_honored (__main__.LifecycleOverrideTests.test_active_lifecycle_honored) ... ok
test_complete_lifecycle_honored (__main__.LifecycleOverrideTests.test_complete_lifecycle_honored) ... ok
test_invalid_lifecycle_falls_through_to_projection (__main__.LifecycleOverrideTests.test_invalid_lifecycle_falls_through_to_projection) ... ok
test_retired_lifecycle_honored (__main__.LifecycleOverrideTests.test_retired_lifecycle_honored) ... ok
test_superseded_records_status_and_pointer (__main__.LifecycleOverrideTests.test_superseded_records_status_and_pointer) ... ok
test_boundary_90_days_is_active (__main__.RecencyHeuristicTests.test_boundary_90_days_is_active) ... ok
test_boundary_91_days_is_dormant (__main__.RecencyHeuristicTests.test_boundary_91_days_is_dormant) ... ok
test_no_date_is_dormant (__main__.RecencyHeuristicTests.test_no_date_is_dormant) ... ok
test_old_date_is_dormant (__main__.RecencyHeuristicTests.test_old_date_is_dormant) ... ok
test_recent_date_is_active_and_untracked (__main__.RecencyHeuristicTests.test_recent_date_is_active_and_untracked) ... ok
test_untracked_flag_true_without_tracker_json (__main__.RecencyHeuristicTests.test_untracked_flag_true_without_tracker_json) ... ok
test_render_contains_viz_cards_rows_and_no_external_refs (__main__.RenderHtmlTests.test_render_contains_viz_cards_rows_and_no_external_refs) ... ok
test_every_plan_dir_is_classified_or_has_explicit_reason (__main__.RepoReconciliationTests.test_every_plan_dir_is_classified_or_has_explicit_reason) ... ok
test_file_route_requires_the_file (__main__.RouteSourceTests.test_file_route_requires_the_file) ... ok
test_file_route_with_file_is_accepted (__main__.RouteSourceTests.test_file_route_with_file_is_accepted) ... ok
test_registry_route_is_not_file_checked (__main__.RouteSourceTests.test_registry_route_is_not_file_checked) ... ok
test_status_order_and_recency_within_group (__main__.SortingTests.test_status_order_and_recency_within_group) ... ok
test_all_done_rolls_up_to_done (__main__.TrackerRollupTests.test_all_done_rolls_up_to_done) ... ok
test_any_blocked_rolls_up_to_blocked (__main__.TrackerRollupTests.test_any_blocked_rolls_up_to_blocked) ... ok
test_mixed_statuses_roll_up_to_active (__main__.TrackerRollupTests.test_mixed_statuses_roll_up_to_active) ... ok
test_explicit_unresolved_record_keeps_reason_and_stays_queued (__main__.UnresolvedReasonTests.test_explicit_unresolved_record_keeps_reason_and_stays_queued) ... ok
test_unresolved_with_route_and_evidence_does_not_count_as_classified (__main__.UnresolvedReasonTests.test_unresolved_with_route_and_evidence_does_not_count_as_classified) ... ok
test_unresolved_without_reason_is_still_visible (__main__.UnresolvedReasonTests.test_unresolved_without_reason_is_still_visible) ... ok

----------------------------------------------------------------------
Ran 31 tests in 3.882s

OK

exit 0
$ python3 scripts/testing/test-ci-test-coverage-gate.py
PASS: gate fails on undeclared/stale/reasonless, passes on declared or exempted; red test fails runner

exit 0
$ python3 scripts/governance/ouros-preflight --json
{"ok": true, "checks": {"activation-manifest": [], "ci-coverage": [], "nix-format": [], "install-order": [], "workflow-groups": [], "evidence": [], "script-headers": []}}

exit 0
```

## Rollback Plan
Revert this commit.

## Residual Risk
Merge queue execution remains unverified.

## Hint Feedback
The skipped invocation case was on line 66. Match paired checks by content.

## Shard 4 contracts workflow trust

Before the concurrency change, `workflow_shapes()` failed at line 69 of `scripts/testing/test-contracts-ci-trust.py`.

```text
AssertionError: .github/workflows/contracts-boundaries.yml: no privileged trigger in S1
```

After removing the `pull_request_target` comparison from both workflows, the same check and `scripts/testing/test-ci-workflow-consolidation.py` passed.

```text
PASS workflow_shapes
Workflow consolidation checks passed
```
