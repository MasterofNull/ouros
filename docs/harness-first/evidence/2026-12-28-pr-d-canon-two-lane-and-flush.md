# Evidence: PR D — Codified Two-Lane VM/Host Verification Split, Post-Switch Live Flush, and Frontier-First SOTA Canon

- Date: 2026-12-28
- Branch: `feat/canon-two-lane-and-flush`
- Base: `origin/main` (`d0a40d650`, after PR #1073 `ouros-vm` and PR #1075 `ouros-live-flush` + `ouros-review-escape` + `ouros-land`)

## Objective
Codify the Prototype-First `proto/*` workflow, post-switch `ouros-live-flush --json` verification, `ouros-review-escape` ingestion, Two-Lane (`vm-verifiable` vs `host-hardware`) verification split, concurrency cap (`<=1 ouros-land/tier0 + <=1 ouros-vm/nix build + <=1-2 Codex workers`), and Frontier-First SOTA rule across `canon/blocks/delivery-workflow{,.summary}.md` and recompile all 6 agent instruction files under the 24,000-byte budget.

## Workflow/Session IDs
- Orchestrator: `Simurg@gemini/neon-medium#29ad4a36`
- Implementer dispatch: `codex-20261228-032849-zv8atc`

## Delegation Decision
- Canon edits and deterministic recompilation routed to Codex (`gpt-6.2-sol`) in an isolated worktree per Rule 17.
- Independent peer review routed to Claude (`sonnet`) via `scripts/ai/aq-land --allow-docs-only`.

## Commands Executed
- `python3 scripts/governance/canon-compile.py --check`
- `wc -c CLAUDE.md .claude/CLAUDE.md AGENTS.md .agent/CODEX.md .agent/GEMINI.md .agent/LOCAL-AGENT.md`
- `git diff --cached --check`

## Validation Evidence
- `scripts/governance/canon-compile.py --check`: exit 0 (deterministic compilation verified)
- All 6 agent instruction files strictly under 24,000 bytes (largest `.agent/CODEX.md` at 23,623 bytes; `CLAUDE.md` at 23,616 bytes)
- `git diff --cached --check`: PASS
- Prerequisite tooling already merged onto `main`: `scripts/system/ouros-vm` (PR #1073), `scripts/system/ouros-live-flush` + `scripts/system/ouros-review-escape` + `ouros-land` (PR #1075)

## Rollback Plan
- Revert this squash commit on `main` via `git revert <merge-sha>`; all canon blocks and compiled instruction files revert atomically.

## Residual Risk
- None: pure canonical instruction update matching tooling already merged on `main`.

## Hint Feedback
- Landing PR D strictly after PR #1073 and PR #1075 guarantees every CLI referenced in canon (`ouros-vm`, `ouros-live-flush`, `ouros-review-escape`, `ouros-land`) exists on `main`.
