## Objective
Fix live `ai-mcp-integrity-check.service` failure (`0 changed, 361 missing` after `nixos-rebuild switch` + `nix-gc`) by building `ai-mcp-source-baseline.sha256` declaratively in the Nix store from `${mcpServerDir}` per generation.

## Workflow/Session IDs
fix-mcp-integrity-declarative-1 / codex-20261231-165828-2alzn2

## Delegation Decision
Bounded live-dogfood slice dispatched to Codex (`gpt-6.2-sol`) covering:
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
