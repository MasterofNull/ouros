## Delivery Workflow (Canonical — all agents)
- Prototype in isolated `proto/*` worktrees from origin/main. Keep main clean except PULSE/backlog.
- Two-Lane Verification Split
  `vm-verifiable` only when the full runtime surface runs in the guest. Land autonomously via `scripts/system/ouros-vm verify` and `aq-land --auto-merge` without host sudo rebuilds.
  Batch `host-hardware` on `proto/*` for owner switch. Exclusions include kernel/hardware drivers, real local LLM/`llama.cpp`, GPU/Vulkan, Home Manager/HUD, host-only desktop services and full host package suite.
- Host load < 10. Max one aq-land/tier0, one ouros-vm/nix build and two Codex workers.
- Frontier-first SOTA. Check frontier-radar-registry.json, aq-hints and AIDB for hardened patterns before features, upgrades or fixes. Explore simpler advances.
- After each switch run installed `ouros-live-flush --json` from /tmp. Require real HTTP checks, zero failed units and passing ouros-boot-verify.service receipt. Ingest REQUEST_CHANGES via ouros-review-escape and add flush guards.
- Commit via `tier0-validation-gate.sh --pre-commit && git commit`. Never use `--no-verify` or push main directly. Land 15–30 file PRs via aq-land after lane validation, Tier-0 and CI. Include docs, evidence, Details, What, How, Why.
- Independent wrapper-hashed receipts only. High/Medium or false evidence → REQUEST_CHANGES. Low → PASS_WITH_FOLLOWUPS.
- No rebuild during DB jobs. All slices require enablement, rebuild (aq-deploy-current), live validation, peer review and owner grant.
- Probe new agents/models/lanes on synthetic data. Start restricted and widen on measured results (probe-reviewer-lane).
- Resume via RESUME.json, PULSE.log and HANDOFF.md. See canon/blocks/delivery-workflow.md.
