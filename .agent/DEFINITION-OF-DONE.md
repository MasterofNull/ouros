---
Status: Canonical (governs all agents)
Owner: hyperd
Last Updated: 2026-07-09
---

# Definition of Done — the Activation Contract

**Why this exists.** Repeatedly, features were built + unit-tested, committed, and marked "done" —
but never wired into the live path, never turned on, never validated in the running system, never
made observable, and never given an operator control. GBNF repair, the correction lane, the Python
QA harness, and the entire F2 scheduler (F2.5) all shipped this way: real work, real tests, **switched
off**. That wastes the tokens/time that built them and silently degrades (or, for training, poisons).

**The rule.** "Committed" ≠ "done." No slice, PRD, plan, phase, or dev cycle is **COMPLETE** until
every feature it ships is attested across all **five activation dimensions** — or carries a conscious,
dated, recorded deferral. This is a hard gate, not a checklist to skip when busy.

## The five dimensions (each needs *evidence*, not a claim)

| # | Dimension | The question | Evidence that satisfies it |
|---|-----------|--------------|----------------------------|
| 1 | **Integrated** | Is it called from the live code path, not just an additive library/module? | The production import/call site (file:line), not a test |
| 2 | **Turned ON** | Is the flag / env / service / route actually enabled in the running system? | Default-on, or the enable in Nix/systemd/config is committed **and** live (`systemctl show`, `curl`) |
| 3 | **Functionally validated (real-world)** | Was it exercised end-to-end in the running system — not only unit tests? | A real invocation + observed correct behavior (command + output). Unit tests are necessary, never sufficient |
| 4 | **Observable** | Can you see its health/output, and would you know if it broke? | Dashboard surface + health-spider probe + a threshold/alert where degradation is possible |
| 5 | **Intervenable** | Where it can produce bad state, can the operator stop/approve/trigger it? | An operator control (pause/approve/reject/trigger CLI or dashboard action) |
| 6 | **PM-tracked (live)** | Does the plan's `tracker.json` editorial reflect this work, so the projected gantt/kanban stays current? | The plan's `tracker.json` items/goals/deps/detection-signals updated as part of the commit — the dashboard then PROJECTS status live from git+systemd. **Status is NEVER hand-typed** (anti-gaming, Rule 20): you update the *editorial* (what the work is, its deps/detection), the projector computes the % from ground truth. A plan under active work with a stale/missing tracker = NOT done. |

Dimensions 4 and 5 apply **when meaningful**: a pure refactor with no runtime surface needs 1–3; a
feature that generates state, trains, or acts autonomously needs all 5. If you skip 4 or 5, say why.
Dimension 6 applies to **any work under a tracked plan** — owner-directed 2026-08-23: PM/management tools
must stay live and current. Update the tracker's editorial in the commit cycle so the projection is
accurate; do NOT hand-edit status/% or the rendered charts (that fakes the very signal they exist to keep
honest). Enforced by `tier0.d/check-pm-tracker`. CANONICAL — Rule 16 parity: this addition must land in
CLAUDE.md / .agent/CODEX.md / .agent/LOCAL-AGENT.md / .agent/GEMINI.md / .agent/WORKFLOW-CANON.md same cycle.

## Live-Activation & Verification-Driven Completion Contract (SOTA 2026-12-28)

Apply all six dimensions. Before editing, define three executable probes per work order with inputs, expected outcomes and exit codes. Retain commands, timestamps and results.

1. Run the pre-failure probe on the baseline. Capture the intended failure and distinguish it from setup errors.
2. Repeat that assertion against the activated Nix closure or installed package. Require success and verify the running executable resolves to that closure. Mocked CI and virtualenv results alone cannot qualify.
3. Inject a controlled fault, unauthorized request or missing dependency. Assert safe rejection and absence of forbidden effects. Use disposable fixtures.

### Work-Order Completion Matrix

Choose the lane covering the entire runtime surface. Apply the triplet to each journey.

| Change | VM proof | Host proof |
| --- | --- | --- |
| NixOS/systemd | Check unit state and exercise its job after guest switch | Verify installed unit and actual device operation |
| API/daemon | Submit authenticated fixture and verify persisted result | Replay through deployed ingress and read back state |
| CLI/Rust | From /tmp invoke installed binary and assert output and exit | Repeat from /tmp against host dependencies |
| Dashboard | Playwright checks panel after guest event | Playwright verifies live host event updates panel |
| Security/sandbox | Exercise permitted and blocked fixture paths | Verify effective host policy with isolated test identity |
| Model/prompt | Run packaged harness against guest-supported backend and assert response schema | Run installed harness on actual accelerator and check task result |
| Docs/canon | Check compiled parity and execute documented guest procedure | Verify installed guidance and replay host procedure |

### Pre-review activation and promotion

Before peer review, activate vm-verifiable slices with `ouros-vm switch` and run the work-order probes. Batch host-hardware slices on `proto/*` for an approved host switch, run the probes and require installed `ouros-live-flush --json` from /tmp.

Record switch start and baseline alerts. Soak the canary for a declared 60–180 seconds. Require zero new alerts (ouros-alerts delta = 0), zero failed units and zero new occurrences in `journalctl --since <switch_ts>` of status=226/NAMESPACE, AppArmor="DENIED", ModuleNotFoundError, OOM-kill or stateful-DB format-skew errors. Check the entire window through soak end. Missing evidence or any breach blocks promotion.

Bind independently wrapper-hashed receipts to `(git_sha, closure_path, passed_probes[], journal_clean)` with baseline failure evidence and soak results. Require matching receipts for ground-truth aq-pm-tracker promotion. Repeat after revision or closure changes. Record escaped runtime defects via `ouros-review-escape record` and add a permanent flush guard reproducing each defect.

Keep flake.lock bumps out of proto/* feature branches. Use dedicated flake-review PRs and verify reader compatibility before switching between proto/* and main to prevent Redis RDB or Postgres on-disk format downgrades.

## Per-slice attestation (paste into the commit body AND the ACTIVATION-AUDIT row)

```
Definition-of-Done attestation — <feature name>
  1 Integrated:   <call site file:line, or N/A + why>
  2 Turned ON:    <how/where enabled + live-verify command>
  3 Validated:    <real-world command + observed result>
  4 Observable:   <dashboard/probe/alert, or "deferred: <reason, date>">
  5 Intervenable: <control, or "N/A: no bad-state surface" / "deferred: <reason, date>">
  6 PM-tracked:   <tracker.json editorial updated (file); status projected — never hand-typed>
```

A **deferral** is legitimate — but it must be *written down* (here + issues-backlog with a date), never
silent. A dimension left blank with no deferral note = the slice is NOT done.

## Where this is enforced (canonical surfaces — keep in sync)
- **Rule 15 (ACTIVATION GATE)** — `CLAUDE.md` + `AGENTS.md` behavioral-rules table (all agents, every session).
- **WORKFLOW-CANON.md Step 8.5 — ACTIVATE + VET** — the gate between COMMIT and "cycle complete."
- **`.agent/ACTIVATION-AUDIT.md`** — the living log: one row per feature, updated until all 5 are green or deferred.
- **`memory/` governing principle** — survives compaction; recalled next session.

## Closing a dev cycle
Before marking a PRD / plan / phase COMPLETE, the orchestrator confirms every feature it shipped has a
green (or consciously-deferred) row in `ACTIVATION-AUDIT.md`. A cycle with a dormant feature is not
complete — it is *paused pending activation*, and that status is recorded, not rounded up to "done."

## Rule 15 contract detail (moved from the canon block, 2026-11-12)

"Committed" is not "done." A slice/PRD/plan/phase/cycle is complete only when every feature it ships is attested across the dimensions above, or carries a written, dated deferral. The attestation is pasted into the commit body and `.agent/ACTIVATION-AUDIT.md`. PM-tracked applies to material work under a tracked plan: update its `tracker.json` editorial with the work, dependencies, priority and detection signals; status is projected from ground truth, never hand-typed. A cycle with a dormant or stale-tracked feature is paused pending activation, not done.
