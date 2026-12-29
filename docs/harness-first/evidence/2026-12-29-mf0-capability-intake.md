# Evidence: MF-0 Capability-Intake Audit (Beads & SynthaDoc)

## Objective
Register and audit `beads` (`gastownhall/beads`) and `synthadoc` (`axoviq/synthadoc`) as deny-by-default candidate entries in `config/agent-capability-intake-candidates.json` to inform the Meta Software Factory v2 adopt-vs-build-native decision (`MF-0`).

## Workflow/Session IDs
- PRD: `.agent/PROJECT-META-FACTORY-V2-PRD.md` (Slice `MF-0`)
- Author lane: Codex (`codex-20261229-110102-1fr5sz`), schema-aligned & verified by orchestrator (`Simurg@gemini/neon-medium#29ad4a36`)

## Delegation Decision
Bounded candidate-registration and audit slice delegated to Codex (`implement`), then verified directly against `config/schemas/agent-capability-intake-candidates.schema.json` and `scripts/ai/aq-capability-intake`.

## Commands Executed
- `scripts/ai/aq-capability-intake audit beads --json`
- `scripts/ai/aq-capability-intake audit synthadoc --json`
- `python3 scripts/testing/test-capability-intake.py`
- `ouros-slice-preflight --repo .`

## Validation Evidence
- `aq-capability-intake audit beads --json`: `"admission": "review-recommended"`, `"state": "proposed"`, `"risk_flags": ["tool-execution", "authority-duplication", "external-integration"]`, `"unsafe_tool_count": 0`.
- `aq-capability-intake audit synthadoc --json`: `"admission": "review-recommended"`, `"state": "proposed"`, `"risk_flags": ["llm-generated-graph-inaccuracy", "mcp-tool-authority-expansion", "external-integration"]`, `"unsafe_tool_count": 0`.
- `python3 scripts/testing/test-capability-intake.py`: PASS (exit 0).
- **Adopt-vs-Build-Native Assessment:**
  - **Beads (`gastownhall/beads`):** Requires Dolt SQL runtime; high packaging/maintenance overhead vs. a zero-dependency pure-`std` Rust `crates/ouros-tickets` crate backed by git JSONL/SQLite that feeds `ouros-tracker` directly. Recommendation: **build native `crates/ouros-tickets`** (adopting Beads's typed DAG semantics: `blocks`, `parent`, `discovered_from`, `ready --disjoint`).
  - **SynthaDoc (`axoviq/synthadoc`):** Strong compile-at-ingest + contradiction-linter pattern, but introduces external LLM/MCP surface. Recommendation: **keep deny-by-default (`proposed`)** while adopting its compile-at-ingest + contradiction/orphan lint pattern natively into `.understand-anything/wiki/` and Help Center `:8890`, re-evaluating SynthaDoc only if multi-format PDF/Office ingestion is needed.

## Rollback Plan
Revert the commit removing the two `proposed` candidate entries from `config/agent-capability-intake-candidates.json`; zero runtime impact since both remain disabled.

## Residual Risk
None; both candidates remain strictly `state: "proposed"`, `review_status: "incomplete"`, `install.type: "disabled-external-repo"`.

## Hint Feedback
Schema validation in `aq-capability-intake` emits a generic message; inspecting `config/schemas/agent-capability-intake-candidates.schema.json` immediately surfaces exact enum constraints for `category`, `maturity`, `permissions.network`, and `risks`.
