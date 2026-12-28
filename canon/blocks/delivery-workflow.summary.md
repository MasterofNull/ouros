## Delivery Workflow (Canonical — all agents)
- Prototype in isolated `proto/*` worktrees from origin/main. Keep main clean except PULSE/backlog.
- **Two-Lane Verification Split** — Iterate and land `vm-verifiable` changes autonomously via `ouros-vm verify` and `ouros-land --auto-merge` without host sudo rebuilds.
  Batch `host-hardware` changes (GPU/Vulkan, Home Manager/HUD, full host package suite) on `proto/*` for owner switch.
- **Concurrency Cap** — At most one `ouros-land`/tier0, one `ouros-vm`/nix build and two Codex workers. Keep host load < 10.
- **Frontier-First SOTA** — Check `frontier-radar-registry.json`, aq-hints and AIDB for hardened patterns before features, upgrades and fixes. Explore simpler novel advances.
- After each switch run `ouros-live-flush --json` from /tmp with installed binaries. Require real HTTP checks, zero failed units and passing ouros-boot-verify.service receipt. Ingest REQUEST_CHANGES escapes via ouros-review-escape and add flush guards.
- Commit via `tier0-validation-gate.sh --pre-commit && git commit`. Land 15–30 file PRs via ouros-land after lane validation, Tier-0 and CI. Include docs and evidence. Details, What, How, Why.
- Independent wrapper-hashed review receipts only. High/Medium or false evidence: REQUEST_CHANGES. Low: PASS_WITH_FOLLOWUPS.
- Resume via RESUME.json, PULSE.log and HANDOFF.md. See canon/blocks/delivery-workflow.md.
