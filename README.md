# Ouros

![NixOS](https://img.shields.io/badge/NixOS-26.11-5277C3?style=flat-square&logo=nixos&logoColor=white)
![Desktop](https://img.shields.io/badge/desktop-COSMIC-F59E0B?style=flat-square)
![Local AI](https://img.shields.io/badge/AI-local--first-0F766E?style=flat-square)
![License](https://img.shields.io/badge/license-AGPL--3.0--or--later-16A34A?style=flat-square)

**A sovereign, local-first NixOS 26.11 operating environment and multi-agent development workstation** — featuring the COSMIC desktop, hardware-aware gaming & performance tuning, a local AI inference & RAG stack, and atomic rollbacks. Zero silent telemetry. Glass-box transparency.

![System overview](./assets/readme/system-overview.svg)

## Why Ouros

- **Sovereign & local-first:** runs offline on your hardware (`llama.cpp`, Qdrant, PostgreSQL, Redis, MCP servers, and the Command Center dashboard at `:8889`).
- **Agent-agnostic multi-agent control plane:** coordinate local models, Codex, Gemini, and Claude under one transparent, auditable rule set — no vendor lock-in.
- **Accessible to starters, unstoppable for systems engineers:** guided first-boot & `ouros` unified CLI for newcomers; declarative NixOS flakes, AppArmor, OPA policy, and unobscured verbose boot/shutdown logs for operators.
- **Rollback by default:** every system update creates a boot-menu generation you can revert in seconds.
- **Upstream reciprocity:** built on the shoulders of NixOS, Linux, COSMIC, llama.cpp, Rust, and dozens of indie maintainers — run `ouros credits` to view every pinned upstream project live.

## Hardware Tiers (Works From 8 GiB Laptops to Multi-GPU Workstations)

| Tier | Hardware | What Runs Out of the Box |
| :--- | :--- | :--- |
| **Tier 0** | `< 12 GiB` RAM / SBC | COSMIC desktop, dev tools, `ouros` CLI, remote/cloud lanes (local LLM disabled safely) |
| **Tier 1** | `16 GiB` RAM / iGPU | Full workstation + compact local dense models (`qwen3-4b`) |
| **Tier 2** | `24–32 GiB` RAM / APU | Full AI stack + local RAG + mid-size models |
| **Tier 3** | `32+ GiB` RAM + Discrete GPU | GPU-accelerated local inference (`Vulkan` / `CUDA` / `ROCm`) + multi-agent orchestration |

Generate a clean, hardware-matched host config on any machine with `ouros-host-init --host <name> --user <user>`.

## Install in 3 Steps

Full walkthrough with prerequisites, TPM2/Secure Boot, and troubleshooting: **[docs/INSTALL.md](docs/INSTALL.md)**.

1. **Install Ouros.** Pick your path:
   - *Blank machine (recommended):* boot the Ouros COSMIC live ISO and click **Install Ouros**.
   - *Existing NixOS host:*
     ```bash
     git clone https://github.com/MasterofNull/ouros.git ~/ouros
     cd ~/ouros && bash nixos-quick-deploy.sh --host <name> --user <user>
     ```
2. **Choose a local model (optional).** After first boot, open the Command Center at <http://127.0.0.1:8889>, go to **Models**, and download a model marked **Recommended** for your hardware.
3. **Verify.**
   ```bash
   ouros status          # live health & service overview
   ouros qa 0            # tiered system & AI stack health suite
   ouros credits         # live upstream attribution ledger
   ```

## Three Ways to Contribute

See **[.github/CONTRIBUTING.md](.github/CONTRIBUTING.md)** and **[docs/development/COMMUNITY-CHARTER.md](docs/development/COMMUNITY-CHARTER.md)**:
- **Starter:** test on your hardware, report friction, improve guides.
- **Tinkerer:** submit a hardware profile under [nix/hosts/community/](nix/hosts/community/README.md) or polish a module.
- **Systems Engineer:** fix upstream CVEs, harden AppArmor/OPA policies, or port hot paths to Rust.

## Documentation Hub

### Getting Started & Configuration

| Guide | Use it for |
| :--- | :--- |
| [docs/INSTALL.md](docs/INSTALL.md) | Single install guide: COSMIC ISO and existing-host paths, first boot, rollback |
| [docs/QUICK_START.md](docs/QUICK_START.md) | Day-2 CLI commands and quick verification |
| [docs/CLEAN-SETUP.md](docs/CLEAN-SETUP.md) | Deploy script flags: build-only, boot staging, recovery mode, rollback |
| [docs/CONFIGURATION-REFERENCE.md](docs/CONFIGURATION-REFERENCE.md) | Host facts, per-machine overrides, and `mySystem.*` Nix options |
| [docs/FLAKE-MANAGEMENT.md](docs/FLAKE-MANAGEMENT.md) | Updating pinned flake inputs safely |

### Desktop, AI Stack & Multi-Agent Control Plane

| Guide | Use it for |
| :--- | :--- |
| [docs/DASHBOARD-VISUAL-GUIDE.md](docs/DASHBOARD-VISUAL-GUIDE.md) | Tour of the Command Center dashboard (`:8889`) |
| [config/model-catalog.yaml](config/model-catalog.yaml) | Hardware-matched local model catalog |
| [docs/LOCAL-AI-STARTER.md](docs/LOCAL-AI-STARTER.md) | First steps with local inference |
| [docs/MCP_SERVERS.md](docs/MCP_SERVERS.md) | MCP servers available to agents |
| [docs/AGENTS.md](docs/AGENTS.md) | Full multi-agent policy and workflow contract |

### Security, Community & Governance

| Guide | Use it for |
| :--- | :--- |
| [docs/BOOT-FS-RESILIENCE-GUARDRAILS.md](docs/BOOT-FS-RESILIENCE-GUARDRAILS.md) | Boot and filesystem failure guardrails |
| [docs/SOPS-NIX-INTEGRATION.md](docs/SOPS-NIX-INTEGRATION.md) | Secrets handling with `sops-nix` (zero plaintext credentials) |
| [docs/development/CREDITS.md](docs/development/CREDITS.md) | Upstream gratitude, sponsors, and reciprocity pledge |
| [docs/development/COMMUNITY-CHARTER.md](docs/development/COMMUNITY-CHARTER.md) | Sovereign, zero-telemetry, glass-box community principles |
| [docs/DOCUMENTATION-INDEX.md](docs/DOCUMENTATION-INDEX.md) | Full repository documentation index |

## Quick Reference

```bash
ouros menu                           # interactive operator & starter menu
ouros qa 0                           # health check for all services
ouros alerts                         # active system & stack alerts
ouros credits                        # upstream dependencies & citation ledger
sudo nixos-rebuild switch --rollback # atomic rollback to previous generation
```

Ports are defined once in `nix/modules/core/options.nix`; never hardcode them. Themes and wallpaper are seeded once at install and belong to you across upgrades.

## Licensing, Attribution & Commercial Use

- **Free & Open Source Forever (`AGPL-3.0-or-later`):** Ouros is free for individuals, indie developers, researchers, educators, and open-source stewards living in reciprocity. See [LICENSE](LICENSE) and [NOTICE](NOTICE) (including AGPLv3 §7(b) attribution requirements and TDM reservation in [ai.txt](ai.txt)).
- **Commercial License:** Organizations deploying Ouros inside closed, proprietary, or non-reciprocal commercial products or services must obtain a commercial license. See [COMMERCIAL-LICENSE](COMMERCIAL-LICENSE), [docs/development/COMMERCIAL-LICENSE.md](docs/development/COMMERCIAL-LICENSE.md), [docs/development/TRADEMARKS.md](docs/development/TRADEMARKS.md), and [docs/development/CLA.md](docs/development/CLA.md).
- **Citation:** Please cite Ouros via [CITATION.cff](CITATION.cff) whenever you build on or publish with it.
