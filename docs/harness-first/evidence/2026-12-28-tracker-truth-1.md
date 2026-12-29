# Tracker projections on 3303842ca

L7 awaits demo capture. K11 awaits owner acceptance. The installed CLI takes a plan directory as its positional argument.

```text
$ bash scripts/governance/tier0.d/check-pm-tracker.sh
[tier0.d/check-pm-tracker] PASS: 33 plan tracker(s) valid + projecting from ground truth
$ scripts/ai/aq-pm-tracker status --all
# Program rollup — 69%  (33 tracked plans)  generated 2026-12-29T06:06:05Z

## Agent authentication and authorization  —  60%  (0/11 shipped)
  Frozen scope AUTH-S0..S2:
    [IN-PROGRESS]  60%  Credential hygiene
    [IN-PROGRESS]  60%  Loopback guard (coordinator landed; switchboard + dashboard open)
    [IN-PROGRESS]  60%  Policy engine + shadow authorization
    [IN-PROGRESS]  60%  UDS listener + peer identity
    [IN-PROGRESS]  60%  Switchboard and API-key containment
    [IN-PROGRESS]  60%  research.fetch SSRF hardening
    [IN-PROGRESS]  60%  Ops MVP
  Follow-on AUTH-S3..S10:
    [IN-PROGRESS]  60%  Enforcement per family
    [IN-PROGRESS]  60%  Client migration off X-API-Key
    [IN-PROGRESS]  60%  Probe/classify unverified services
    [IN-PROGRESS]  60%  aq-confine sandbox integration

## Agent work durability across reboots, restarts and crashes  —  60%  (0/10 shipped)
  D: durability MVP:
    [IN-PROGRESS]  60%  CLAUDE_CODE_TMPDIR on persistent disk + 0700 dirs
    [IN-PROGRESS]  60%  retention: archiver + user timer
    [IN-PROGRESS]  60%  work ledger + writer lib
    [IN-PROGRESS]  60%  findings checkpoints in briefs
    [IN-PROGRESS]  60%  aq-work-resume + runner user services + linger
    [IN-PROGRESS]  60%  aq-reboot-ready
    [IN-PROGRESS]  60%  extend delegation-dir guard to all work paths
  D2: coordinator + housekeeping:
    [IN-PROGRESS]  60%  coordinator state to /var/lib
    [IN-PROGRESS]  60%  restart reconcile of runs
    [IN-PROGRESS]  60%  aq-archive (zstd) + worktree retirement

## Agentic routing: risk/complexity classification, assignment, multi-review, preflight  —  35%  (0/8 shipped)
  MVP slices:
    [IN-PROGRESS]  60%  Plan frozen
    [IN-PROGRESS]  60%  S1 local preflight + normalized dispatch evidence
    [IN-PROGRESS]  60%  S2 core classification + multi-review enforcement
    [IN-PROGRESS]  60%  S3 assignment defaults + Agent coverage
  Later phases:
    [DESIGNED   ]  10%  Launch profiles
    [DESIGNED   ]  10%  Modality probes (transcript + keyframes for media)
    [DESIGNED   ]  10%  Wider enforcement + calibrated content signals
    [DESIGNED   ]  10%  Coordinator/tracker integration + shadow lane qualification

## Approval Control Plane — beginner-friendly human-in-the-loop  —  91%  (9/10 shipped, 9 SHIPPED (unverified))
  Design + review:
    [SHIPPED (unverified)] 100%  PRD R2 (folds WYSIWYS/replay/downgrade + recovery/headless)
    [SHIPPED (unverified)] 100%  Per-slice design packets P0-P4 (+P1b) + folded reviews
  Build (P0-P4):
    [SHIPPED (unverified)] 100%  P0 — approval-request record + audited executor
    [SHIPPED (unverified)] 100%  P1 — WebAuthn signing service core
    [SHIPPED (unverified)] 100%  P2 — approval surface (route + accessible view)
    [SHIPPED (unverified)] 100%  P3 — runbook automation engine
    [SHIPPED (unverified)] 100%  P1b — lost-authenticator recovery
    [SHIPPED (unverified)] 100%  P4 — headless/rescue aq-approve CLI
  Deploy (UI/UX functioning):
    [SHIPPED (unverified)] 100%  Deploy — wire the surface into the live dashboard (dev-mode)
  Harden + activate (deferred):
    [DESIGNED   ]  10%  Harden + activate — confined services, real WebAuthn/owner keys, real effects

## aq-decide local decision engine  —  60%  (0/11 shipped)
  Frozen scope DEC-S0..S4:
    [IN-PROGRESS]  60%  Fix routing_decisions producer
    [IN-PROGRESS]  60%  aq-decide library, config, CLI (shadow)
    [IN-PROGRESS]  60%  Nix options, bge-small embed unit, counters
    [IN-PROGRESS]  60%  Task-profile routing shadow
    [IN-PROGRESS]  60%  Egress friction rules table (W2-S7)
    [IN-PROGRESS]  60%  First learned head via T1
    [IN-PROGRESS]  60%  Retry/escalate and RAG shadow; reranker
  Deferred DEC-S5..S10:
    [IN-PROGRESS]  60%  T2 LLM tier
    [IN-PROGRESS]  60%  Decide endpoint, dashboard card, drift alerts
    [IN-PROGRESS]  60%  Approvals triage and commit-evidence WARN
    [IN-PROGRESS]  60%  GLiClass ONNX candidate evaluation

## AQ-OS Capabilities — skills, workflows, roles, commands (honest)  —  100%  (9/9 shipped, 6 SHIPPED (unverified))
  Skills library (65):
    [SHIPPED    ] 100%  Skills library — 65 skill modules + index + aq-skill-suggest
    [SHIPPED    ] 100%  Skill routing (aq-skill-suggest + agent filter)
  Workflows (26):
    [SHIPPED (unverified)] 100%  Workflow engine + 26 defined workflows
    [SHIPPED (unverified)] 100%  WORKFLOW-CANON (shared 8-step contract)
  Roles (agent-agnostic):
    [SHIPPED (unverified)] 100%  Role: orchestrator (agent-agnostic)
    [SHIPPED (unverified)] 100%  Role: implementer (cheapest-eligible)
    [SHIPPED (unverified)] 100%  Role: reviewer + binding-acceptance (independent)
  Slash-commands (11):
    [SHIPPED (unverified)] 100%  Slash-commands (11: /prime, /commit, /plan-feature, /execute, etc.)
  Capability discovery & readiness (aq-capabilities):
    [SHIPPED    ] 100%  Capability discovery & readiness engine (aq-capabilities)

## Foundation C — confinement + capability-lease security spine  —  48%  (0/9 shipped)
  ALA — asymmetric lease authority:
    [IN-PROGRESS]  60%  ALA minter (Ed25519 confined authority)
  enforce-asymmetric-verify:
    [IN-PROGRESS]  60%  enforce() asymmetric verify + flag flip
  C2-SCI — scheduler-context issuer:
    [IN-PROGRESS]  60%  C2-SCI issuer + service + gate/dispatch + coverage (B1-B4)
    [NOT-STARTED]   0%  C2-SCI activation (SOPS key + enable + flag + 2 polish)
  C6 — epoch authority + scheduler revocation gate:
    [IN-PROGRESS]  60%  C6-P0 trust anchors (owner keys + schemas)
    [IN-PROGRESS]  60%  C6 main — epoch authority + slot_queue revocation fence (B1-B4)
    [DESIGNED   ]  10%  C6 activation (A1 owner key + enable + flag)
    [IN-PROGRESS]  60%  TEG C1 — Trusted Execution Gateway (C6-B3R, the real C6-B3 seam completion)
  C4 — network confinement:
    [IN-PROGRESS]  60%  C4 — network confinement (last cycle)

## AQ-OS Installer & Quick-Deploy Experience — golden path  —  100%  (11/11 shipped, 11 SHIPPED (unverified))
  P0 — Contract + inventory:
    [SHIPPED (unverified)] 100%  aqos-install-plan-v1 schema
    [SHIPPED (unverified)] 100%  trusted resolver/compiler
    [SHIPPED (unverified)] 100%  mySystem installer-owned field set
    [SHIPPED (unverified)] 100%  deterministic hardware detector
    [SHIPPED (unverified)] 100%  module catalog + metadata
    [SHIPPED (unverified)] 100%  versioned AI-fit policy + model catalog
    [SHIPPED (unverified)] 100%  inert execution verifier
  P1 — Golden-path guided flow (non-destructive):
    [SHIPPED (unverified)] 100%  AQ-OS Workstation golden profile
    [SHIPPED (unverified)] 100%  guided TUI over active engine
    [SHIPPED (unverified)] 100%  guided/manual parity suite (4 layers)
  P2 — Local AI-assist (optional):
    [SHIPPED (unverified)] 100%  local AI proposal adapter

## AQ-OS Requirements — honest program-level completion (owner review required)  —  78%  (9/16 shipped, 3 UNVERIFIED, 9 SHIPPED (unverified))
  Foundations (A-C, T):
    [SHIPPED (unverified)] 100%  Foundation A
    [SHIPPED (unverified)] 100%  Foundation B (contract kernel + parity vectors, L-series)
    [UNVERIFIED ]  40%  Foundation C (capability-lease + confinement spine)
      held: evidence includes untrusted gemini-antigravity PRs #586 since 2026-10-27; clear via review receipt or later trusted commit
    [SHIPPED (unverified)] 100%  Dedicated guest PID 1 evaluation (system-dev queue)
  Products (D-G):
    [IN-PROGRESS]  60%  Product D
    [IN-PROGRESS]  60%  Product E
    [IN-PROGRESS]  55%  Product F — one CLI (aq <noun> <verb>) + command center
    [IN-PROGRESS]  55%  Product G
    [UNVERIFIED ]  40%  HERDR — operator observation surface (H1/H2)
      held: evidence includes untrusted gemini-antigravity PRs #584, #604, #605 since 2026-10-27; clear via review receipt or later trusted commit
  Tracks (V, S, F):
    [SHIPPED (unverified)] 100%  Track V — Verified Factory (sealed oracles, risk-tiered gates)
    [UNVERIFIED ]  40%  Track S — Defensive Security architecture
      held: evidence includes untrusted gemini-antigravity PRs #582, #583, #586, #611, #616 since 2026-10-27; clear via review receipt or later trusted commit
    [SHIPPED (unverified)] 100%  Track F — Flat collaborative factory (F1/F2/F3)
  Cross-cutting requirements:
    [SHIPPED (unverified)] 100%  Beginner-friendly human control (ACP)
    [SHIPPED (unverified)] 100%  The 20 HARD behavioral rules (governance)
    [SHIPPED (unverified)] 100%  Agent parity (canonical changes across all agent files)
    [SHIPPED (unverified)] 100%  Dashboard/observability parity (every blank -- is a bug)

## AQ-OS Services — honest integration/validation inventory  —  100%  (23/23 shipped, 23 SHIPPED (unverified))
  Core runtime (always-on):
    [SHIPPED (unverified)] 100%  ai-aidb (vector DB service)
    [SHIPPED (unverified)] 100%  ai-hybrid-coordinator
    [SHIPPED (unverified)] 100%  ai-switchboard
    [SHIPPED (unverified)] 100%  ai-drop-daemon
    [SHIPPED (unverified)] 100%  ai-otel-collector + ai-tempo (observability)
  Agent DB management + cleanup:
    [SHIPPED (unverified)] 100%  ai-aidb-reindex (DB reindex)
    [SHIPPED (unverified)] 100%  ai-crystallize-sessions (session/DB cleanup)
    [SHIPPED (unverified)] 100%  ai-pgvector-bootstrap
  Health + monitoring:
    [SHIPPED (unverified)] 100%  ai-health-spider
    [SHIPPED (unverified)] 100%  ai-stack-health-monitor
    [SHIPPED (unverified)] 100%  ai-mcp-process-watch
    [SHIPPED (unverified)] 100%  aq-qa integration test pipeline
  Security + audit:
    [SHIPPED (unverified)] 100%  ai-security-audit
    [SHIPPED (unverified)] 100%  ai-npm-security-monitor
    [SHIPPED (unverified)] 100%  ai-mcp-integrity-check
    [SHIPPED (unverified)] 100%  ai-audit-sidecar
  Learning + training:
    [SHIPPED (unverified)] 100%  ai-autonomous-improvement
    [SHIPPED (unverified)] 100%  ai-training-ingest
    [SHIPPED (unverified)] 100%  ai-local-training-loop
    [SHIPPED (unverified)] 100%  ai-prompt-eval
  Sync + ingest:
    [SHIPPED (unverified)] 100%  lore-sync (kernel lore/mailing-list sync)
    [SHIPPED (unverified)] 100%  nvd-sync (CVE/NVD sync)
    [SHIPPED (unverified)] 100%  ai-sync-knowledge-sources

## AQ-OS Tools — honest integration/validation inventory  —  100%  (13/13 shipped, 13 SHIPPED (unverified))
  Context compression toolchain:
    [SHIPPED (unverified)] 100%  headroom (payload compression proxy)
    [SHIPPED (unverified)] 100%  lean-ctx (MCP context runtime)
  Delegation lanes (CLI):
    [SHIPPED (unverified)] 100%  delegate-to-local (Qwen lane)
    [SHIPPED (unverified)] 100%  delegate-to-codex (headless)
    [SHIPPED (unverified)] 100%  aq-loop (outer agentic loop)
  MCP servers:
    [SHIPPED (unverified)] 100%  MCP hybrid-coordinator
    [SHIPPED (unverified)] 100%  MCP aidb (query/recall)
    [SHIPPED (unverified)] 100%  MCP github
  OSINT tools:
    [SHIPPED (unverified)] 100%  bbot (OSINT recon)
    [SHIPPED (unverified)] 100%  maigret (OSINT username)
    [SHIPPED (unverified)] 100%  mosaic (OSINT aggregation)
  Governance + PM CLIs:
    [SHIPPED (unverified)] 100%  aq-pm-tracker (this PM projector)
    [SHIPPED (unverified)] 100%  aq-event (event log / grants)

## Athena patterns: source trust, topic-drift nudge, dual-threshold budget  —  60%  (0/4 shipped)
  Bounded slices:
    [IN-PROGRESS]  60%  Skeptical-prior source trust
    [IN-PROGRESS]  60%  Rate-limited topic-drift memory nudge
    [IN-PROGRESS]  60%  Dual-threshold loop budget
  Activate:
    [IN-PROGRESS]  60%  Live validation and enforce decision

## Capability Integration — no derelict capabilities (MVP)  —  90%  (7/10 shipped, 1 UNVERIFIED, 7 SHIPPED (unverified))
  measure:
    [SHIPPED (unverified)] 100%  restore aq-* usage logging
    [UNVERIFIED ]  40%  capability audit tool + baseline
      held: evidence includes untrusted gemini-antigravity PRs #555 since 2026-10-27; clear via review receipt or later trusted commit
    [SHIPPED (unverified)] 100%  audit on timer + RSI regression feed
  discover:
    [BUILT      ]  80%  agent-loaded capability index
  honest claims:
    [SHIPPED (unverified)] 100%  honest catalog/tracker claims
  dead triage:
    [SHIPPED (unverified)] 100%  dead-candidate triage
  wire unused:
    [SHIPPED (unverified)] 100%  wire unused capabilities into workflows
  flagship gaps:
    [SHIPPED (unverified)] 100%  vector DB integrity + routing
    [BUILT      ]  80%  understand-anything fully integrated
    [SHIPPED (unverified)] 100%  meta-optimization + query expansion made real

## Control-plane consolidation (bounded contexts, contracts, single-owner guards)  —  25%  (0/20 shipped)
  MVP: S0, S1, S1c, S1d, S1e, S2, S1b, S4, S4a, S3, S13, S13b, S12:
    [IN-PROGRESS]  60%  Freeze rev 5: confirm exact DESIGN.md and tracker.json, decide D11-D14
    [IN-PROGRESS]  60%  Rust contract guard on the existing registry (D-R5-3), ADRs, summary
    [DESIGNED   ]  10%  Upstream register, schema, checks, attribution guard (D-R5-5)
    [DESIGNED   ]  10%  C1/C2/C3/C5 gates and the Node-free supported install (D-R5-2)
    [DESIGNED   ]  10%  Privileged contracts workflow (fixed, hash-pinned; option C), due 2026-12-16
    [DESIGNED   ]  10%  Shared v3 admission, grant contract and local-only waiver (D-R5-1)
    [IN-PROGRESS]  60%  aq-land-queue sole queue via NATS/flock lock (D-R5-4)
    [IN-PROGRESS]  60%  Per-model availability API via LiteLLM Router :4000 (A2, DO-4)
    [DESIGNED   ]  10%  Recovery owners: approvals, PENDING intents, workflow checkpoints (A2, A9)
    [IN-PROGRESS]  60%  Routing owner via LiteLLM Router: ResolvedRunPlan & route-policy admission (A1, DO-1)
    [DESIGNED   ]  10%  lite profile and offline installer runbook (D-R5-6)
    [DESIGNED   ]  10%  Capability-lease runtime enforcement, contingent on the S13 probe (D21)
    [DESIGNED   ]  10%  MVP exit audit
  Follow-on (after the feature freeze exits):
    [DESIGNED   ]  10%  aq-update-unified + bounded nh spike (A5, DO-3 allowances)
    [DESIGNED   ]  10%  One remediator (provisional) + health schema (A7, DO-6)
    [IN-PROGRESS]  60%  Branch-mutation lock via NATS/flock DistributedLock
    [DESIGNED   ]  10%  Memory facade + DO-7 (A6)
    [DESIGNED   ]  10%  Loop retry-budget convergence
    [DESIGNED   ]  10%  Shim map, duplicate ratchet, canon zero-net, PRD three-line header
    [DESIGNED   ]  10%  Experience capture (A8), after its REVISE verdicts are resolved

## Coordination-safety: isolate implementer lanes in worktrees; only orchestrator commits main  —  95%  (3/4 shipped, 2 SHIPPED (unverified))
  worktree-isolate delegation scripts:
    [SHIPPED (unverified)] 100%  worktree-isolate delegate-to-codex + delegate-to-local
  discipline doc + parity:
    [BUILT      ]  80%  discipline doc + parity (Rule 16)
  backstop concurrent-staging guard:
    [SHIPPED    ] 100%  backstop concurrent-staging guard
  concurrent-dispatch validation:
    [SHIPPED (unverified)] 100%  concurrent-dispatch validation + visibility

## Delivery loop simplification: receipts off-branch, gate placement, aq-land, aq-update, RSI-convened rounds  —  60%  (0/5 shipped)
  Frozen MVP:
    [IN-PROGRESS]  60%  Off-branch review receipts + live disposition
    [IN-PROGRESS]  60%  Gate placement by criteria
    [IN-PROGRESS]  60%  aq-land in the repo
    [IN-PROGRESS]  60%  aq-update: one-command refresh, sync, deploy, validate
    [IN-PROGRESS]  60%  RSI convenes expert rounds

## Durable Proactive On-Call Agent Mesh, High-Frequency Triage, and Pi-Style Streaming UI  —  60%  (0/6 shipped)
  contracts and threat model:
    [IN-PROGRESS]  60%  architecture, threat model, schema contracts and UI specifications
  system 1 triage engine:
    [IN-PROGRESS]  60%  system 1 high-frequency triage engine (aq-triage)
  durable agent runtime:
    [IN-PROGRESS]  60%  durable agent runtime core (aq-durable) and effect reconciliation
  autonomous on-call daemon:
    [IN-PROGRESS]  60%  autonomous on-call daemon (aq-oncalld) and isolated implementers
  pi-style streaming canvas:
    [IN-PROGRESS]  60%  pi-style multi-agent streaming canvas and operator interaction plane
  end-to-end verification:
    [IN-PROGRESS]  60%  end-to-end incident-to-canvas verification and activation gate

## ECC outcome parity and native AQ-OS integration  —  82%  (5/8 shipped, 1 UNVERIFIED, 4 SHIPPED (unverified))
  freeze corrected evidence:
    [UNVERIFIED ]  40%  corrected parity evidence and coordinator contract
      held: evidence includes untrusted gemini-antigravity PRs #585 since 2026-10-27; clear via review receipt or later trusted commit
  native capability resolution:
    [SHIPPED    ] 100%  extend native capability-gap resolution
  provider projection:
    [SHIPPED (unverified)] 100%  canonical provider projection compiler
  lifecycle events:
    [SHIPPED (unverified)] 100%  typed lifecycle event adapter
  hermetic evaluation:
    [IN-PROGRESS]  60%  hermetic candidate evaluation evidence
  portable CI:
    [SHIPPED (unverified)] 100%  portable GitHub CI pack
  operator and eval refinements:
    [SHIPPED (unverified)] 100%  operator diagnostics and eval dimensions
  approval-gated CD:
    [IN-PROGRESS]  60%  separately approval-gated CD

## Experience capture: per model/agent/role/version tracking with recency+version weighting  —  28%  (0/12 shipped)
  Freeze:
    [FROZEN     ]  20%  Freeze rev5 PRD and owner decisions
  Baseline (MVP):
    [IN-PROGRESS]  60%  Baseline snapshot and metric-trust checks
  Phase 2 (gated):
    [IN-PROGRESS]  60%  Capture lib, sanitizer, codex+gemini wrappers
    [IN-PROGRESS]  60%  Join review receipt, author and reviewer outcomes
    [IN-PROGRESS]  60%  Cards, efficiency metric, report/dashboard/QA/hints
  Post-Phase-2:
    [DESIGNED   ]  10%  Wire claude, local and fanout wrappers
    [DESIGNED   ]  10%  Version priors and release-note intake
    [DESIGNED   ]  10%  Rollup and retention
    [DESIGNED   ]  10%  Divergence alerts, replay, per-instance cards
    [DESIGNED   ]  10%  Experiment engine with bounded exploration
    [DESIGNED   ]  10%  Calibrated ranking
    [DESIGNED   ]  10%  Routing weights and automatic promotion

## Factory Gate/Check Template Reproduction — greenfield + brownfield injection  —  100%  (7/7 shipped, 4 SHIPPED (unverified))
  codify portable gate bundle:
    [SHIPPED    ] 100%  codify the portable gate bundle
  stack adapters:
    [SHIPPED    ] 100%  stack adapters (py/node/rust/go/nix/generic)
  greenfield injection:
    [SHIPPED    ] 100%  greenfield injection
  brownfield retrofit:
    [SHIPPED (unverified)] 100%  brownfield retrofit (non-destructive)
  factory-start precondition + parity:
    [SHIPPED (unverified)] 100%  factory-start precondition + parity + docs
  risk-tiered gate policy:
    [SHIPPED (unverified)] 100%  risk-tiered gate policy (cross-cutting B)
  all-agent enforcement + validation:
    [SHIPPED (unverified)] 100%  all-agent enforcement + cross-lane validation (cross-cutting A)

## Factory shared agentic toolchain  —  100%  (5/5 shipped, 1 SHIPPED (unverified))
  ST-1 — inert Nix module and installer contract:
    [SHIPPED    ] 100%  Default-off shared toolchain installer projection
  ST-2 — aq-tool live on-demand runtime reach:
    [SHIPPED    ] 100%  ST-2 — aq-tool live on-demand runtime reach
  ST-3 — capability manifest declaration and readiness check:
    [SHIPPED    ] 100%  ST-3 — capability manifest declaration/record and readiness check
  ST-4 — governed contribute-back flow:
    [SHIPPED    ] 100%  ST-4 — governed contribute-back flow
  Owner-gated activation:
    [SHIPPED (unverified)] 100%  Enable selected host and rebuild

## Frontier-Evidence Intake + Autopilot  —  88%  (7/10 shipped, 7 SHIPPED (unverified))
  FA — Autopilot infrastructure (the loop):
    [SHIPPED (unverified)] 100%  backlog + aq-frontier CLI
    [SHIPPED (unverified)] 100%  source catalog + quality metrics
    [SHIPPED (unverified)] 100%  relevance + concept coverage
    [SHIPPED (unverified)] 100%  on-demand context + seam wiring
    [SHIPPED (unverified)] 100%  auto-fold approved -> plan trackers
    [SHIPPED (unverified)] 100%  on-demand scan-topic refresh
    [SHIPPED (unverified)] 100%  parity sweep backstop
  FE — Verified candidates (adopt via benchmark gate):
    [IN-PROGRESS]  60%  PRM-as-verify signal (local agent)
    [IN-PROGRESS]  60%  GEPA build-time prompt compile
    [IN-PROGRESS]  55%  Landlock/eBPF egress pin

## Greenlight gating decoupled from commits; series and flood landing  —  56%  (0/5 shipped)
  G: greenlight MVP:
    [IN-PROGRESS]  55%  aq-land merge freshness (BEHIND -> update-branch -> re-wait CI)
    [IN-PROGRESS]  55%  aq-greenlight on merged-with-main tree
    [IN-PROGRESS]  60%  pre-commit accepts exact-tree greenlight
    [IN-PROGRESS]  55%  local gates in CI env, load-tolerant timeouts
  G2: flood mode:
    [IN-PROGRESS]  55%  land runner --mode series|flood

## Herdr Agent Operations — persistent AQ-OS terminal presentation  —  52%  (2/5 shipped, 2 SHIPPED (unverified))
  H0 — capability intake:
    [SHIPPED (unverified)] 100%  Deny-by-default capability intake
  H1 — inert packaging:
    [SHIPPED (unverified)] 100%  Pinned package and inert operator surface
  H2 — monitored presentation:
    [IN-PROGRESS]  60%  Deterministic workspace and monitoring projection
  H3 — brokered panes:
    [NOT-STARTED]   0%  Brokered and confined agent panes
  H4 — dogfood and cutover:
    [NOT-STARTED]   0%  Dogfood, reconstruction and cutover

## Learning attribution boundary  —  50%  (0/4 shipped)

## Local Context Supply Chain — front-loaded retrieval-gated context  —  100%  (3/3 shipped, 3 SHIPPED (unverified))
  Slice 0.1 assembler:
    [SHIPPED (unverified)] 100%  context_assembler.py + dispatch wiring + test
  Slice 0.2 enforcement:
    [SHIPPED (unverified)] 100%  read_file backstop gate in agent_executor
    [SHIPPED (unverified)] 100%  Remove git_add/git_commit from local tool set

## Network Profile Interoperability  —  82%  (4/5 shipped, 4 SHIPPED (unverified))
  Build:
    [SHIPPED (unverified)] 100%  N0 pure resolver contract
    [SHIPPED (unverified)] 100%  N1 passive projection + Service Coverage
    [SHIPPED (unverified)] 100%  N2 legacy-default executor + watchdog
    [SHIPPED (unverified)] 100%  N2 activation gate hardening
    [DESIGNED   ]  10%  N3 owner two-network canary + cutover

## Ouros v0.1.0-alpha Public Launch & Universal Onboarding  —  54%  (0/8 shipped)
  Phase 1 — Shippable First Contact (Zero-Nix Install):
    [IN-PROGRESS]  60%  L1 — CI-Built Signed COSMIC ISO Release Workflow
    [IN-PROGRESS]  60%  L2 — Hardware-Agnostic Host Generator (ouros-init + aq-hw-profile)
  Phase 2 — Progressive Disclosure Onboarding (Starter <-> Operator):
    [IN-PROGRESS]  60%  L3 — First-Boot Welcome & 1-Click Local Model Wizard
    [IN-PROGRESS]  60%  L4 — Dashboard :8889 Starter vs. Operator Toggle + Glass-Box Reveal
  Phase 3 — Community & Reciprocity Engine:
    [IN-PROGRESS]  60%  L5 — 1-Click Beginner Project Starters (Web, Game, Python/Rust, Embedded, AI Lab)
    [IN-PROGRESS]  60%  L6 — Community Hardware Profiles, CONTRIBUTING.md, CREDITS.md & Reciprocity Charter
  Phase 4 — Public v0.1.0-alpha Release & Discovery Loop:
    [DESIGNED   ]  10%  L7 — Front-Door README.md, 90s Real Demo Capture & v0.1.0-alpha Release Pack
    [IN-PROGRESS]  60%  L8 — Zero-Telemetry ouros-doctor --report Issue Bundle Generator

## Ouros SOTA Bringup, Consolidation, Frontier v2 & Closed-Loop RSI  —  58%  (0/12 shipped)
  Waves 0-2 — Runtime Stability, Memory, Live Visual Maps & Vetting:
    [IN-PROGRESS]  65%  llama-cpp cgroup v2 MemoryLow/MemorySwapMax + idle-priority timers
    [IN-PROGRESS]  55%  Live WS/SSE topology, subsystems traffic matrix & fail-closed ouros-vet
  Wave 3 — Ouros Branding, COSMIC-Synced Quickshell HUD & DX CLIs:
    [IN-PROGRESS]  55%  COSMIC-synced Quickshell HUD, Settings GUI, Tides/Moon, Hourly Weather & Ouros Branding
  Consolidation Slices 1-3 — LiteLLM, OTel/Tempo/Temporal UI & CodeQL:
    [IN-PROGRESS]  65%  Consolidation Slice 1: Unified LiteLLM (:4000) Routing + OTel Export
    [IN-PROGRESS]  65%  Consolidation Slice 2: Live Workflow Trace Canvas, Inline Tempo Waterfall & Dashboard XSS
    [IN-PROGRESS]  55%  Consolidation Slice 3: 100% First-Party Production CodeQL Fixes + aistack_actions.py Split
  Wave 4 — Frontier v2, lib.fileset, Security Containment & Top 10 High-ROI:
    [IN-PROGRESS]  55%  Wave 4A: Unified aq-research v2 (157 sources + 4 live APIs) & OPA Convergence Guard
    [IN-PROGRESS]  55%  Wave 4B: Nix lib.fileset.toSource Scoping (5-10x Faster Rebuilds)
    [IN-PROGRESS]  55%  Wave 4C + Top 10 #1: MCP Schema Pinning Gate (54 tools), CaMeL Taint & aq-bwrap-sandbox
    [IN-PROGRESS]  55%  Wave 4D + Top 10 #2/#3/#6/#7/#8: KV Slot-Save, Bi-Temporal Memory, OTel GenAI, Promptfoo & Step Journal
  Closed-Loop RSI, Anti-Pattern Guards & PR Queue Drain:
    [IN-PROGRESS]  55%  Closed-Loop Alert-to-Drop RSI, Anti-Pattern Guards & Rebuild Grace
    [IN-PROGRESS]  55%  A2A Agent Card, Legacy :8085 Migration, PRD Re-Evaluation & PR Queue Drain

## Portfolio classification and tracking coverage  —  100%  (3/3 shipped, 3 SHIPPED (unverified))
  Coverage visibility:
    [SHIPPED (unverified)] 100%  Expose classification coverage in portfolio dashboard
  Source reconciliation:
    [SHIPPED (unverified)] 100%  Individually classify indexed plan records
    [SHIPPED (unverified)] 100%  Map goals, slices, tasks, and actions to SSOT sources

## Public & Community Factory Domain Packs (Open Reciprocity & Games-as-Security)  —  9%  (0/7 shipped)
  Phase 1 — Portable Kit & Exploit-Closure Reciprocity:
    [IN-PROGRESS]  60%  DP1 — Portable Core Factory Kit (factory-pack-core)
    [NOT-STARTED]   0%  DP2 — Exploit-Closure & Upstream Reciprocity Pack
  Phase 2 — Kernel, Upgrades & Web/Network Infra Packs:
    [NOT-STARTED]   0%  DP3 — Kernel, OS & Low-Level Hardening Pack
    [NOT-STARTED]   0%  DP4 — Zero-Stale Language, Runtime & Dependency Upgrade Pack
    [NOT-STARTED]   0%  DP5 — Secure-by-Default Web, API & Network Infrastructure Pack
  Phase 3 — Games as Security & Shared Defensive Commons:
    [NOT-STARTED]   0%  DP6 — Games as Security (Red-vs-Blue Arenas & Netcode Hardening)
    [NOT-STARTED]   0%  DP7 — Shared Open Defensive Commons (Rulepacks & Auto-Immunization)

## Security advisory catalog  —  56%  (0/4 shipped)
  PLAN_READY_WITH_FOLLOWUPS slices 1-4:
    [IN-PROGRESS]  55%  Records, seeds and triage
    [IN-PROGRESS]  55%  Registry adapters and sweeper
    [IN-PROGRESS]  60%  Visibility on /durable/sweeper
    [IN-PROGRESS]  55%  Promotion, reconcile and revoke

## software-dev-factory-rollout  —  60%  (0/11 shipped)
  Kit v0.1 (MVP: init + doctor, signed):
    [IN-PROGRESS]  60%  Kit blockers B1/B2/B5/B17/B18 + commit-msg matrix
    [IN-PROGRESS]  60%  Kit template dir + clean-scan (no signing/release)
    [IN-PROGRESS]  60%  init/doctor via existing installer from the local clone
    [IN-PROGRESS]  60%  Kit CI, review-disposition workflow, SHA-pin audit
  Retrofit, update, parity:
    [IN-PROGRESS]  60%  retrofit with foreign-hook refusal
    [IN-PROGRESS]  60%  Mendocino retrofit E2E (T17)
    [IN-PROGRESS]  60%  update with merge-file, rollback (T13)
    [IN-PROGRESS]  60%  Parity engine, exceptions, HANDOFF/RESUME schemas
    [IN-PROGRESS]  60%  Canon compile, skills subset, worktree helper, learn
    [IN-PROGRESS]  60%  check-kit-parity + tier0 core refactor split
    [IN-PROGRESS]  60%  Optional layers (host-nixos, sandbox, mcp-plugins, local-model)
```
