<div align="center">

<img src="./assets/branding/ouros/ouros-emblem-256.png" alt="Ouros Ouroboros Emblem" width="124" />

<br />

<img src="./assets/readme/ouros-hero-banner.svg" alt="Ouros — Sovereign, Local-First NixOS Operating Environment &amp; Multi-Agent Workstation" width="100%" />

<br /><br />

![NixOS 26.11](https://img.shields.io/badge/NixOS-26.11-10b981?style=for-the-badge&logo=nixos&logoColor=0a0c0a&labelColor=0a0c0a)
![COSMIC Desktop](https://img.shields.io/badge/Desktop-COSMIC-f5c542?style=for-the-badge&labelColor=0a0c0a)
![Local AI](https://img.shields.io/badge/AI-Local--First-10b981?style=for-the-badge&labelColor=0a0c0a)
![Agent Agnostic](https://img.shields.io/badge/Agents-Agnostic-f5c542?style=for-the-badge&labelColor=0a0c0a)
![License](https://img.shields.io/badge/License-AGPL--3.0--or--later-10b981?style=for-the-badge&labelColor=0a0c0a)

<br />

**[Install in 3 Steps](#install-in-3-steps)** · **[Live Command Center](#command-center--live-observability)** · **[Architecture](#system-architecture)** · **[Hardware Tiers](#hardware-tiers-03)** · **[Contribute](.github/CONTRIBUTING.md)** · **[Licensing](#licensing-attribution--commercial-use)**

</div>

---

# Ouros

**A sovereign, local-first NixOS 26.11 operating environment and multi-agent development workstation** — featuring the COSMIC desktop, hardware-aware gaming & performance tuning, a local AI inference & RAG stack, and atomic rollbacks. Zero silent telemetry. Glass-box transparency.

## Why Ouros

- **Sovereign & local-first:** runs offline on your hardware (`llama.cpp`, Qdrant, PostgreSQL, Redis, MCP servers, and the Command Center dashboard at `:8889`).
- **Agent-agnostic multi-agent control plane:** coordinate local models, Codex, Gemini, and Claude under one transparent, auditable rule set — no vendor lock-in.
- **Accessible to starters, unstoppable for systems engineers:** guided first-boot & `ouros` unified CLI for newcomers; declarative NixOS flakes, AppArmor, OPA policy, and unobscured verbose boot/shutdown logs for operators.
- **Rollback by default:** every system update creates a boot-menu generation you can revert in seconds.
- **Upstream reciprocity:** built on the shoulders of NixOS, Linux, COSMIC, llama.cpp, Rust, and dozens of indie maintainers — run `ouros credits` to view every pinned upstream project live.

---

## Command Center & Live Observability

<div align="center">

<img src="./assets/readme/command-center-hero.png" alt="Ouros AI Command Center Dashboard" width="100%" />

<br />

<table>
  <tr>
    <td width="50%" align="center">
      <img src="./assets/readme/command-center-demo.gif" alt="Ouros Command Center Live Demo" width="100%" />
      <br />
      <sub><strong>Live Operations Walkthrough</strong> — real-time service health, model hot-swap, and QA telemetry</sub>
    </td>
    <td width="50%" align="center">
      <img src="./assets/readme/command-center-services.png" alt="Ouros Services &amp; Active Defense Panel" width="100%" />
      <br />
      <sub><strong>System &amp; Active Defense Panel</strong> — systemd units, CrowdSec, AppArmor, and live alerts</sub>
    </td>
  </tr>
</table>

</div>

---

## System Architecture

<div align="center">
  <img src="./assets/readme/ouros-architecture-map.svg" alt="Ouros 4-Layer System Architecture Map" width="100%" />
</div>

<br />

<div align="center">
  <img src="./assets/readme/ouros-rsi-loop.svg" alt="Ouros Closed-Loop Verification &amp; Recursive Self-Improvement" width="100%" />
</div>

---

## Hardware Tiers 0–3

<div align="center">
  <img src="./assets/readme/ouros-hardware-tiers.svg" alt="Ouros Hardware Tiers 0 to 3 Automatic Right-Sizing" width="100%" />
</div>

| Tier | Hardware | What Runs Out of the Box |
| :--- | :--- | :--- |
| **Tier 0** | `< 12 GiB` RAM / SBC | COSMIC desktop, dev tools, `ouros` CLI, remote/cloud lanes (local LLM disabled safely) |
| **Tier 1** | `16 GiB` RAM / iGPU | Full workstation + compact local dense models (`qwen3-4b`) |
| **Tier 2** | `24–32 GiB` RAM / APU | Full AI stack + local RAG + mid-size models |
| **Tier 3** | `32+ GiB` RAM + Discrete GPU | GPU-accelerated local inference (`Vulkan` / `CUDA` / `ROCm`) + multi-agent orchestration |

Generate a clean, hardware-matched host config on any machine with `ouros-host-init --host <name> --user <user>`.

---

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
