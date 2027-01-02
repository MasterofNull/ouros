## Objective

Promote alerts, RSI and health-spider to ouros commands with aq compatibility.

## Workflow/Session IDs

CONSOL-CORE-OPS-1 R3, codex-20270101-001836-mulaab.
CONSOL-CORE-OPS-1 R4, codex-20270101-002553-3ltjbs.

## Delegation Decision

One bounded delegate handled the three entry points and their callers. Integration belongs to the orchestrator.

## Commands Executed

- `python3 scripts/testing/test-consol-core-ops.py`
- `python3 scripts/testing/test-aq-rsi.py`
- `python3 scripts/testing/test-boot-stability-regressions.py`
- `python3 scripts/testing/test-oncall-rebuild-guard.py`
- `bash scripts/governance/tier0.d/check-activation-manifest.sh`
- `nix-instantiate --parse nix/modules/services/mcp-servers.nix >/dev/null`
- `bash scripts/governance/repo-structure-lint.sh`
- `bash scripts/governance/check-script-header-standards.sh`
- `python3 -m py_compile scripts/ai/{aq,ouros}-{alerts,rsi,health-spider} scripts/testing/test-{consol-core-ops,boot-stability-regressions,oncall-rebuild-guard}.py`
- `bash -n scripts/system/ouros`

R4 ran the 12 updated pytest suites, the consolidation test, both Nix parses, the contract and activation checks, repo structure lint, header validation, Python compilation and Bash syntax checks.
## Validation Evidence

R4 passed the consolidation tests including uniqueness of CI IDs, both Nix parses, syntax checks and structure lint. Header validation selected no targets. The activation manifest reported 58 entries, zero failures and zero warnings. The contract gate reported zero violations and zero stale warnings across 1579 tracked files. The base ratchet rejected four renamed exceptions. R4 removed the stale entries, used direct usage imports and annotated coordinator references with coordinator-http.
The 12 suites passed across two runs. Pytest reported 167 passed and six subtests passed. The remaining Semgrep test passed separately with a writable SEMGREP_LOG_FILE and SEMGREP_ENABLE_VERSION_CHECK=0. Nix used a writable XDG_CACHE_HOME. Git diff whitespace checks passed.

## Rollback Plan

Revert the promotion as a unit, restoring the original implementations, service path, dispatcher, manifest, allowlist and test registration.

## Residual Risk

Service activation requires deployment verification. Installed commands take precedence over worktree fallbacks.
The findings directory was read-only.

## Hint Feedback

Prepend the worktree scripts directory to PATH when comparing dispatcher help with local implementations.

## R5

```text
$ python3 scripts/testing/test-aq-usage-logging.py
PASS: aq-* usage logging (hooks, schema, no arg values, kill switch, non-fatal, coverage, audit preference)
$ bash scripts/governance/tier0.d/check-contracts.sh --ci
[tier0.d/check-contracts] PASS: contracts (29 decisions, 2 endpoints, 9 tools, 345 exceptions; base ratchet applied)
[tier0.d/check-contracts] PASS: boundaries (1579 files scanned, 702 calls within the dated baseline, 0 new violations)
```
