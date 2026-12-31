## Slice

WEIGHT-PROVENANCE-1

## Summary

The CLI checks publisher membership and pin format, hashes GGUF files, and scans templates and responses.

## Files Changed

- config/model-trust-policy.json
- scripts/security/ouros-model-verify
- scripts/testing/test-ouros-model-verify.py
- config/ci-checks.json
- docs/harness-first/evidence/2026-12-30-weight-provenance-1.md

## Verification

All commands exited 0. Compilation produced no output.

```
python3 -m py_compile scripts/security/ouros-model-verify scripts/testing/test-ouros-model-verify.py
python3 -m unittest scripts/testing/test-ouros-model-verify.py
...
----------------------------------------------------------------------
Ran 3 tests in 2.138s

OK
./scripts/governance/repo-structure-lint.sh --all
[repo-structure] PASS: structure policy checks passed (all).
```

## Risks and Mitigations

Compare the reported digest with an independently authenticated pin. Pattern matching can miss obfuscation and flag benign shell examples. Header checks leave tensor contents unexamined.

## Wiring Contract

CI registers the subprocess tests. Operators invoke audit-source, audit-gguf and scan-output directly. Synthetic inputs exercised all three commands. Runtime enforcement remains pending.

## Rollback

Revert the five listed changes together.

## Follow-ups

Integrate digest comparison into promotion and exercise output scanning with live traffic.

## Objective

Bounded slice verified in isolated worktree `codex-20261230-111941-a1wxwh` and live QEMU NixOS VM (`ouros-vm verify --target ouros-vm-core --cache --json`, `passed: true`).

## Workflow/Session IDs

- Worktree: `codex-20261230-111941-a1wxwh`
- Persona: `Simurg@gemini/neon-medium#29ad4a36`

## Delegation Decision

Implemented by Codex (`gpt-6.2-sol`) in an isolated git worktree per Rule 17; independently verified and VM-tested by orchestrator.

## Commands Executed

See `## Verification` section and live QEMU VM verification (`scripts/system/ouros-vm verify --target ouros-vm-core --cache --json`).

## Validation Evidence

Unit tests, `repo-structure-lint.sh`, and live QEMU NixOS VM verification (`0` failed units, `Declarative health check passed.`, `ouros grade` `security A+ 100`, `passed: true`).

## Rollback Plan

Revert this single atomic squash commit on `main`.

## Residual Risk

Low; host activation applies on the next scheduled owner `nixos-rebuild switch`.

## Hint Feedback

Registered tests in both `paths[]` and `tests[]` of `tests-aq` in `config/ci-checks.json`.
