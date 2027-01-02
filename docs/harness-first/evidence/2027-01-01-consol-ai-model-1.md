# CONSOL-AI-MODEL-1

## Objective

Promote the benchmark, adoption, cache warmup and package upgrade commands to the ouros namespace.

## Workflow/Session IDs

CONSOL-AI-MODEL-1 / codex-20270101-050303-zjrjsh

## Delegation Decision

Codex handled the review fixes in an isolated worktree. The orchestrator owns integration.

## Scope

Four Python entrypoints, compatibility shims, Nix installation, activation references and CI coverage.

## Evidence

The Nix installation links each legacy command to its canonical executable. The warmup wrapper retains its grounding environment. The authority registry contains no matching command references.

## Validation

Run the following checks against the candidate commit.

- python3 scripts/testing/test-consol-ai-model.py
- python3 scripts/testing/test-aq-usage-logging.py
- bash scripts/governance/tier0.d/check-ci-test-coverage.sh
- bash scripts/governance/tier0.d/check-activation-manifest.sh
- bash scripts/governance/tier0.d/check-contracts.sh --ci

## Commands Executed

The five test commands appear below with their captured output.

## Validation Evidence

### python3 scripts/testing/test-aq-model-adopt-weight-gate.py

```text
......
----------------------------------------------------------------------
Ran 6 tests in 0.012s

OK
```

### python3 scripts/testing/test-local-model-perf-and-routing.py

```text
.......
----------------------------------------------------------------------
Ran 7 tests in 0.914s

OK
```

### python3 scripts/testing/test-model-bench-and-adopt.py

```text
PASS test_synthetic_gguf_moe_hybrid_ssm_mtp_and_flags
PASS test_real_qwen36_gguf_if_present
PASS test_capability_registry_ssot_schema
PASS test_aq_model_adopt_cli_inspect_plan_and_apply_gate
PASS test_aq_model_bench_cli_and_mocked_http
PASS test_dashboard_local_perf_enrichment
PASS test_hardened_systemd_no_tmp_import_and_store_registry_resolution
```

### python3 scripts/testing/test-pkg-upgrade-and-flake-hygiene.py

```text
test_nixos_rocm_removed_from_flake_lock (__main__.FlakeHygieneTests.test_nixos_rocm_removed_from_flake_lock) ... ok
test_nixos_rocm_removed_from_flake_nix (__main__.FlakeHygieneTests.test_nixos_rocm_removed_from_flake_nix) ... ok
test_script_executable_and_has_usage_hook (__main__.FlakeHygieneTests.test_script_executable_and_has_usage_hook) ... ok
test_audit_flags_stale_and_duplicate_nixpkgs_and_soak_violation (__main__.PkgUpgradeAuditTests.test_audit_flags_stale_and_duplicate_nixpkgs_and_soak_violation) ... ok
test_audit_live_flake_lock_json (__main__.PkgUpgradeAuditTests.test_audit_live_flake_lock_json) ... ok
test_plan_dry_run_json_for_llama_litellm_nixpkgs (__main__.PkgUpgradePlanTests.test_plan_dry_run_json_for_llama_litellm_nixpkgs) ... ok
test_plan_enforces_48h_soak_gate_rejects_too_fresh_candidate (__main__.PkgUpgradePlanTests.test_plan_enforces_48h_soak_gate_rejects_too_fresh_candidate) ... ok
test_plan_rejects_min_age_below_48h (__main__.PkgUpgradePlanTests.test_plan_rejects_min_age_below_48h) ... ok

----------------------------------------------------------------------
Ran 8 tests in 0.479s

OK
```

### python3 scripts/testing/test-consol-ai-model.py

```text
.
----------------------------------------------------------------------
Ran 1 test in 1.041s

OK
```

## Residual Risk

Help checks cover argument parsing. Host activation requires deployment.

## Rollback Plan

Revert the migration commit as a unit.

## Hint Feedback

Use the policy headings when recording test results.
