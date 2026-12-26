# PRD: Ouros Sterile Identity, Multi-User RBAC, Thin Deployment Flake & Monotonic AAA Scorecard

Status: Active
Owner: MasterofNull
Last Updated: 2026-12-26

## 1. Objective

Transform Ouros (`github:MasterofNull/ouros`) from a single-user deployment repo into a **sterile, multi-user, role-based (RBAC), upstream-inheriting operating platform** backed by a **monotonic AAA quality scorecard (`ouros-grade`)**:

1. **Zero Personal Identity in Public Repo**: zero hardcoded usernames, hostnames, passwords, or `/home/<user>` paths anywhere in `nix/modules/`, `nix/hosts/_example/`, `nix/hosts/community/`, or `scripts/`.
2. **Multi-User Role-Based Access Control (`mySystem.users`)**: every deployment declares its own users and role tiers (`admin`, `operator`, `developer`, `starter`, `guest`) with strict OS, Polkit, Home Manager, OPA, and AI-memory isolation.
3. **Upstream Flake + Local Thin Deployment Layer (`ouros.lib.mkHost`)**: hardware facts, drivers, system services, and per-user configs inherit automatically from `github:MasterofNull/ouros` via `ouros update` and `ouros hardware-refresh` with zero merge conflicts and atomic rollback.
4. **Monotonic AAA Quality Standard (`ouros-grade`)**: machine-projected subsystem grades (`A+`–`F`) across Security, Verification, Zero-Debt, Performance, and UX, locked by a CI non-regression ratchet.

---

## 2. Architecture & Frozen Contracts

### 2.1 Layer Separation (Upstream vs Deployment)

| Layer | Local Deployment (`/etc/ouros/` or private org repo) | Upstream Ouros (`github:MasterofNull/ouros`) |
| :--- | :--- | :--- |
| **Hardware & Drivers** | `hardware-configuration.nix`, `facter.json` / `facts.nix` (UUIDs, CPU/GPU/iGPU, RAM/VRAM tier, mobile/storage/firmware facts) | Driver stacks (NVIDIA/AMD/Intel/ARM), `nixos-hardware`, `fwupd`, PipeWire, kernel tuning, GPU-layer presets |
| **System & Deployment** | `flake.nix` (`inputs.ouros.url = "github:MasterofNull/ouros/stable"`), `host.nix` (`hostName`, `profile`, `mySystem.users`, overrides), local SOPS secrets | `ouros.lib.mkHost`, all NixOS modules, AppArmor/OPA policies, AI stack, Dashboard `:8889`, `ouros-*` CLIs |
| **Per-User Config** | `users/<name>.nix` (role, SSH keys, git identity, personal packages/dotfiles, Starter ↔ Operator toggle) | `ouros.homeModules.<role>` (shell, editor/LSP, COSMIC presets, tool/agent safety policies) |

### 2.2 Declarative Role Matrix (`mySystem.users.<name>.role`)

| Role | Unix Groups & Polkit | AI Stack, OPA & Execution Boundary |
| :--- | :--- | :--- |
| **`admin`** | `wheel`, `ouros-admin`, `ai-stack`; Polkit rebuild/secrets/user mgmt | Full local + remote lanes, policy & model catalog management |
| **`operator`** | `ouros-operator`, `systemd-journal`, `ai-stack` (read/diag); no `wheel` | Dashboard `:8889` health/QA/alerts, diagnostics, no secret read |
| **`developer`** | `ouros-dev`, `ai-stack`, optional `podman`/`libvirtd`; no `wheel` | Local LLM + coding agents inside **own** Bubblewrap/cgroup cell & workspace |
| **`starter`** | `ouros-starter`, standard desktop; no `wheel`/container/system access | Guided UI mode, starter projects, read-only `/query` + sandboxed chat |
| **`guest`** | Ephemeral restricted session; no `ai-stack` | No system tools; optional rate-limited read-only Q&A |

### 2.3 Service-UID & Zero-Trust Boundaries
- **Zero human-owned system daemons**: every daemon (`ai-hybrid`, `ai-aidb`, `ai-switchboard`, `ouros-oncall`, `ouros-dashboard`) runs under a dedicated locked system UID with `systemd-analyze security` score `< 2.0` (SAFE).
- **Authentication**: kernel-verified `SO_PEERCRED` on local Unix sockets; per-user scoped tokens or org OIDC JWT (`{ sub, role, groups }`) on HTTP (`:8003`, `:8885`, `:8889`).
- **Authorization**: fail-closed OPA Rego policy evaluating `(user.role, action, resource)`.
- **Memory & Workspace Isolation**: shared read-only knowledge in AIDB/Qdrant; private user memory partitioned by `tenant_id == uid` + `0700` home dirs + per-user cgroup/Bubblewrap slices.

### 2.4 Update & Hardware Refresh Workflows
- **`ouros update [--check] [--channel stable|main]`**: runs `nix flake update ouros` in `/etc/ouros`, shows `nvd` closure diff, validates schema migrations (`lib.mkRenamedOptionModule`), and switches atomically (`ouros rollback` reverts in 1 step).
- **`ouros hardware-refresh`**: re-runs `ouros-host-init --refresh-hardware` + `nixos-facter` to update **only** local hardware facts without touching `mySystem.users`, secrets, or custom overrides.

### 2.5 Monotonic AAA Scorecard (`ouros-grade`)
Computes deterministic `A+`–`F` grades per subsystem from live ground truth (never hand-typed):
1. **Security**: `systemd-analyze security < 2.0`, AppArmor enforcing, OPA fail-closed, SBOM + signed releases, adversarial red-team suite pass.
2. **Verification**: real booted `nixosTest` (QEMU) install/update/rollback/multi-user-isolation + fuzz/property tests + chaos fault-injection + zero-flake CI.
3. **Zero-Debt**: `clippy -D warnings`, `basedpyright`/`ruff` 0-debt ratchet, `statix`/`deadnix`/`nixfmt`, Rule 23 active wiring, `check-no-hardcoded-identity`.
4. **Performance Budgets**: CLI cold start `< 50 ms`, Tier 0/1 idle RAM caps, coordinator p95 latency, Nix closure size (`<= 5%` regression gate).
5. **Human Experience**: 15-minute blind-user install test, actionable error messages, glass-box `>_ Show Command/Nix` UI toggle.

---

## 3. Frozen Slice Breakdown & Acceptance Criteria

| Slice | Scope | Primary Acceptance Test |
| :--- | :--- | :--- |
| **M0 — Sterile Identity** | Move `nix/modules/services/oncalld.nix` to dedicated `ouros-oncall` UID; add sterile NEW `nix/hosts/ouros-ci-reference/`; decouple personal `nix/hosts/hyperd/` to local-only; add Tier-0 NEW `check-no-hardcoded-identity.sh` | `check-no-hardcoded-identity.sh` fails on injected `hyperd` / `/home/<user>` and passes on repo; `nix eval` passes on `ouros-ci-reference` |
| **M1 — Multi-User RBAC Schema** | Add `mySystem.users.<name>` option & role-to-group/Polkit/Home-Manager module; deprecate `primaryUser` via `lib.mkRenamedOptionModule` compatibility bridge | Nix evaluation + `nixosTest` proves 4 distinct users (`admin`/`operator`/`developer`/`starter`) get exact expected groups, Polkit rules, and `0700` home isolation |
| **M2 — AI Stack RBAC & Isolation** | Add `SO_PEERCRED` socket auth, per-user token/OIDC claims, OPA Rego gate on `:8003`/`:8889`, and `tenant_id` memory partitioning | Adversarial test proves User B (`developer`/`starter`) receives `403` attempting to read User A's memory or call `admin` routes |
| **M3 — Thin Deployment Flake & Updates** | Export `ouros.lib.mkHost` & `ouros.homeModules.<role>`; update `ouros-host-init` to emit `/etc/ouros/`; ship `ouros update` and `ouros hardware-refresh` | End-to-end test generates `/etc/ouros/`, evaluates against upstream `ouros.lib.mkHost`, updates lockfile, and preserves custom user/host overrides |
| **M4 — `ouros-grade` AAA Scorecard** | Build `ouros-grade` CLI (JSON + table), Dashboard `:8889` panel, and Tier-0 monotonic grade-floor ratchet | `ouros-grade --json` computes live subsystem grades; CI fails when a synthetic regression drops a subsystem below its locked floor |

---

## 4. Non-Goals & Rollback Limits
- Do not break existing `hyperd-ai-dev` local deployments during migration — keep a clean `primaryUser` compatibility bridge until `hyperd` migrates to `/etc/ouros/`.
- Do not introduce mandatory external cloud identity providers — SSSD/LDAP/OIDC remains strictly opt-in so solo/offline deployments work with zero network dependencies.
- Every slice ships independently via isolated worktree, Tier-0 gate, independent reviewer receipt, and `aq-land`.
