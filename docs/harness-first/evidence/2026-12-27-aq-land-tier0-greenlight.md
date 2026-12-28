# Evidence: Slice F15 — Reuse Fresh Tree-SHA Tier0 Greenlight Receipts in scripts/ai/aq-land

## Date
2026-12-27

## Scope
- `scripts/ai/aq-land`
- `scripts/governance/tier0-validation-gate.sh`
- `scripts/testing/test-aq-land.py`

## Change Summary
Eliminates redundant ~146s double-`tier0` re-runs in `scripts/ai/aq-land` when `scripts/governance/tier0-validation-gate.sh --pre-commit` has already passed on the exact same `HEAD^{tree}` SHA within 30 minutes on a clean checkout.
- `scripts/governance/tier0-validation-gate.sh` writes a worktree- and branch-scoped tree-SHA greenlight receipt upon `--pre-commit` exit 0.
- `scripts/ai/aq-land` checks for a fresh (<30 min) exact-HEAD-tree receipt on a clean checkout before creating a throwaway worktree for `gate_committed()`. Fails closed on mismatch, staleness, dirty checkout, or `AQ_LAND_FORCE_TIER0=1`.

## Verification
- `python3 -m py_compile scripts/ai/aq-land scripts/testing/test-aq-land.py` → PASS (exit 0)
- `bash -n scripts/governance/tier0-validation-gate.sh` → PASS (exit 0)
- `python3 scripts/testing/test-aq-land.py Greenlight` → `Ran 1 test in 0.089s OK`

## Activation & Rollback
- Active immediately for all `ouros-land` / `scripts/ai/aq-land` invocations after merge.
- Set `AQ_LAND_FORCE_TIER0=1` to bypass receipt reuse and always execute `tier0` unconditionally, or `git revert` to roll back.

## Review Hardening (Round 2)
- Bound receipt publication in `scripts/governance/tier0-validation-gate.sh` to non-empty staged diffs at `merge-base(origin/main, HEAD)` with a clean working tree or `--staged-isolated`, recording `base_commit`.
- Required matching `base_commit` in `scripts/ai/aq-land` `reuse_greenlight()` and verified `python3 scripts/testing/test-aq-land.py Greenlight` (`Ran 1 test in 0.063s OK`).
