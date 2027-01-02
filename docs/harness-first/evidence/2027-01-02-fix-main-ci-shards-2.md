# FIX-MAIN-CI-SHARDS-2

## Objective

Restore green `contracts-boundaries` and `Manifest test groups` shards 1, 2, and 4 on `main` by:
1. Inlining `audit_egress_volume()` in `scripts/ai/lib/claude-background-worker.sh` instead of dynamically sourcing `../delegate-to-claude`.
2. Matching both single-line and multiline `alejandra`-formatted `StateDirectory` entries for the 4 llama services in `scripts/testing/test-model-safety-packaging.py`.
3. Adding `profile.lite` to `config/aqos-mysystem-fieldset-v1.json` (matching `#1181`) and re-pinning `receipt["mac_hmac_sha256"]` in `scripts/testing/test-aqos-install-execution.py`.

## Workflow/Session IDs

- Slice: `FIX-MAIN-CI-SHARDS-2`
- Implementer dispatch: `codex-20270102-100703-xrjrsr`

## Delegation Decision

- Orchestrator (`Simurg@gemini/neon-medium#29ad4a36`) dispatched bounded 3-fix P0 `main` CI slice to Codex (`gpt-6.2-sol`) per Rule 17, verified locally, and landed via `aq-land` with independent `sonnet` review.

## Commands Executed

```sh
bash -n scripts/ai/lib/claude-background-worker.sh
./scripts/governance/tier0.d/check-contracts.sh
python3 scripts/testing/test-model-safety-packaging.py
python3 scripts/testing/test-aqos-mysystem-fieldset.py
python3 scripts/testing/test-aqos-install-execution.py
./scripts/governance/ouros-preflight --json
python3 -m py_compile scripts/testing/test-{model-safety-packaging,aqos-install-execution}.py
```

## Validation Evidence

All commands exited 0. Bash syntax and Python compilation were silent. The original receipt assertion failed at line 79 before re-pinning.

```text
[tier0.d/check-contracts] PASS: contracts (29 decisions, 2 endpoints, 9 tools, 339 exceptions; base ratchet applied)
[tier0.d/check-contracts] PASS: boundaries (0 files scanned, 0 calls within the dated baseline, 0 new violations)
test-model-safety-packaging: all checks passed
test-aqos-mysystem-fieldset: ok fields=17
test-aqos-install-execution: ok 9/9
{"ok": true, "checks": {"activation-manifest": [], "ci-coverage": [], "nix-format": [], "install-order": [], "workflow-groups": [], "evidence": [], "script-headers": []}}
```

## Rollback Plan

Revert this commit as a unit.

## Residual Risk

The boundaries scan covered zero files. The worker audit still requires runtime verification.

## Hint Feedback

Check catalog consumers and receipt fixtures together after profile changes.

## Activation / Wiring Status

The worker calls its local audit. The fieldset and installer tests passed locally. CI confirmation is pending.
