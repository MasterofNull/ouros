# Wave 1 path containment

## Objective

Confine JSONL, session, warm archive, plan and checkpoint access for alerts #4035–#4045 and #3251. Scope #4051 to Charmbracelet vhs 0.12.1 because its Go project postdates the 2021 VHS product.

## Workflow/Session IDs

codex-20261226-200723-iv1nq8

## Delegation Decision

One bounded headless slice with integration review assigned to the orchestrator.

## Commands Executed

```sh
python3 -m py_compile ai-stack/mcp-servers/hybrid-coordinator/extensions/model_optimization.py ai-stack/mcp-servers/hybrid-coordinator/memory_crystallizer.py ai-stack/mcp-servers/hybrid-coordinator/knowledge/context_lifecycle_manager.py ai-stack/mcp-servers/hybrid-coordinator/extensions/auto_tool_select_handlers.py ai-stack/orchestration/agent_hq.py scripts/testing/test-codeql-path-containment.py
python3 scripts/testing/test-codeql-path-containment.py
python3 scripts/testing/test-ci-checks-manifest.py
bash scripts/testing/check-harness-first-pr-evidence-gate.sh
```

## Validation Evidence

All four exited zero. Compilation produced no output. Remaining outputs in order follow.

```text
.Skipping jsonl path outside model optimization state dir: outside
....
----------------------------------------------------------------------
Ran 5 tests in 0.387s

OK
PASS test_changed_selection
PASS test_ci_true_missing_tool_fails
PASS test_coverage
PASS test_coverage_missing_paths
PASS test_diff_failure_runs_all
PASS test_missing_tool_warns_and_fail_exits_nonzero
PASS test_no_duplicate_json_keys
PASS test_only_unknown_fails
PASS test_schema
PASS: no changed files in diff; skipping
```

## Rollback Plan

Revert the slice together with both CI registrations and the version-specific ignore.

## Residual Risk

CodeQL and Grype reruns remain pending. Concurrent symlink replacement can race path checks. The evidence gate skipped the empty diff. Recheck the CPE by 2027-02-15.

## Hint Feedback

Existing realpath checks already confined paths. Explicit resolved Path checks now sit beside the filesystem operations.
