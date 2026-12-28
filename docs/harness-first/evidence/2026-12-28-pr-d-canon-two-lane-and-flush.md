# Evidence: PR D — Codified Two-Lane VM/Host Verification Split, Post-Switch Live Flush, and Frontier-First SOTA Canon

- Date: 2026-12-28
- Branch: `feat/canon-two-lane-and-flush`
- Base: `origin/main` (`d0a40d650`, after PR #1073 `scripts/system/ouros-vm` and PR #1075 `ouros-live-flush` + `ouros-review-escape` + `aq-land`)

## Objective
Codify the Prototype-First `proto/*` workflow, post-switch `ouros-live-flush --json` verification, `ouros-review-escape` ingestion, Two-Lane (`vm-verifiable` vs `host-hardware`) verification split, concurrency cap (`<=1 aq-land/tier0 + <=1 scripts/system/ouros-vm/nix build + <=2 Codex workers`), and Frontier-First SOTA rule across `canon/blocks/delivery-workflow{,.summary}.md` and recompile all 6 agent instruction files under the 24,000-byte budget.

## Workflow/Session IDs
- Orchestrator: `Simurg@gemini/neon-medium#29ad4a36`
- Implementer dispatch: `codex-20261228-032849-zv8atc`

## Delegation Decision
- Canon edits and deterministic recompilation routed to Codex (`gpt-6.2-sol`) in an isolated worktree per Rule 17.
- Independent peer review runs via `scripts/ai/aq-land --lanes sonnet --allow-docs-only`.

## Commands Executed
- `python3 scripts/governance/canon-compile.py --write && python3 scripts/governance/canon-compile.py --check`
- `wc -c CLAUDE.md .claude/CLAUDE.md AGENTS.md .agent/CODEX.md .agent/GEMINI.md .agent/LOCAL-AGENT.md`
- `git diff --cached --check`

## Validation Evidence
```text
$ python3 scripts/governance/canon-compile.py --check
OK: no canon drift
$ wc -c CLAUDE.md .claude/CLAUDE.md AGENTS.md .agent/CODEX.md .agent/GEMINI.md .agent/LOCAL-AGENT.md
 23968 CLAUDE.md
 23968 .claude/CLAUDE.md
 23747 AGENTS.md
 23975 .agent/CODEX.md
 23945 .agent/GEMINI.md
 23327 .agent/LOCAL-AGENT.md
142930 total
```
- Prerequisite tooling already merged onto `main`: `scripts/system/ouros-vm` (PR #1073), `scripts/system/ouros-live-flush` + `scripts/system/ouros-review-escape` (PR #1075) and `scripts/ai/aq-land`

## Rollback Plan
- Revert this squash commit on `main` via `git revert <merge-sha>`; all canon blocks and compiled instruction files revert atomically.

## Residual Risk
- None: pure canonical instruction update matching tooling already merged on `main`.

- Policy governs lane classification. `scripts/system/ouros-vm` does not yet check eligibility programmatically, so a reviewer could misclassify host-dependent work.
- Landing PR D strictly after PR #1073 and PR #1075 guarantees every CLI referenced in canon (`scripts/system/ouros-vm`, `ouros-live-flush`, `ouros-review-escape`, `scripts/ai/aq-land`) exists on `main`.
