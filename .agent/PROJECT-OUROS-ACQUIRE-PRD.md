# PRD: Ouros Guided Asset & Model Acquisition (`ouros acquire`)

- **Status:** PLAN_READY
- **Owner:** MasterofNull
- **Author Lane:** `Simurg@gemini`
- **Date:** 2026-12-26
- **Goal:** Provide a Prism Launcher–style browser-assisted acquisition flow for remote models, keyboard/hardware firmware, optional packs, and remote agent OAuth logins — with **zero stored remote API tokens** in Ouros.

---

## 1. Problem Statement
Users and developers frequently need external assets that cannot or should not be bundled inside the NixOS flake closure:
- Local LLM GGUF weights (Hugging Face public and gated repos, Whisper weights, embedding models)
- Vendor hardware definitions and firmware (e.g., QMK/VIA `.json` keymaps and `.bin`/`.uf2` firmware)
- Optional domain packs and remote AI agent lane logins (Claude, Codex, Gemini)

Requiring users to generate, copy, paste, rotate, and store static Hugging Face or vendor API tokens creates friction, credential-leak risk, and onboarding drop-off.

## 2. Architecture: Prism Launcher Pattern (Zero Stored Tokens)
Modeled after Prism Launcher's deferred browser-download workflow:

1. **Hardware-Aware Local Catalog (Zero Auth):**
   - Reads host facts (`facts.nix` / `/etc/ouros/facts.nix`: RAM, VRAM, GPU vendor, acceleration class) and tags every catalog entry with a live fit badge (`Fits`, `CPU-Only`, `Exceeds RAM`).
   - Catalog entries are declarative JSON/YAML manifests with `id`, `kind` (`gguf-model`, `firmware`, `via-keymap`, `pack`), `source_url`, `auth_mode` (`public` | `browser-guided`), `expected_filename`, `sha256`, `magic_header`, and `target_dir`.
2. **Public Direct Download (`auth_mode: public`):**
   - Anonymous HTTPS download with resume (`Range`), progress reporting, SHA-256 verification, and magic-byte validation (`GGUF` header for `.gguf` files).
3. **Browser-Assisted Guided Download (`auth_mode: browser-guided`):**
   - Opens the exact upstream download or license-acceptance URL in the user's real browser via `xdg-open` (leveraging the user's existing browser session / passkey / license click).
   - Watches `~/Downloads` (or accepts drag-and-drop into the Command Center `:8889` modal) for the expected file.
   - Once the download completes (no `.part`/`.crdownload` suffix and stable mtime/size), verifies **SHA-256** and **magic bytes**, rejects corrupt or mismatched files cleanly, and atomically moves the file into its canonical target path with least-privilege permissions.
4. **Remote Agent Lanes (Browser OAuth, Zero Static Keys):**
   - A **"Connect Lane in Browser"** action launches each agent CLI's native OAuth / device-code flow (`gemini`, `codex`, `claude`) so Ouros never asks for or persists raw API keys.
5. **Custom XDG URI Handler (`ouros://acquire?...`):**
   - Registers `x-scheme-handler/ouros` so links in the Help Center (`:8890`), Command Center (`:8889`), and documentation launch the guided acquisition flow in one click.

## 3. Security & Confinement Invariants
- **Zero Static Token Storage:** Ouros never prompts for, writes, or caches remote provider API tokens for asset downloads.
- **Fail-Closed Integrity:** Every placed file MUST pass SHA-256 verification (when pinned in manifest) and format/magic-byte check (`GGUF` for models, valid JSON for VIA definitions, bounded size limits) before atomic placement.
- **No Path Traversal:** Target paths are strictly resolved against an allowlisted canonical root map (`/var/lib/llama-cpp/models`, `~/.local/share/ouros/assets`, `~/.config/ouros/keyboards`) via `Path.resolve()` containment checks.
- **Active-Seat Only:** Browser launch and `~/Downloads` watch run under the logged-in desktop user's session, never as `root`.

## 4. Bounded Implementation Slices
| Slice | Scope | Acceptance Criteria |
| :--- | :--- | :--- |
| **A1** | NEW `scripts/system/ouros-acquire` CLI + NEW `config/acquire-catalog.json` manifest schema + `~/Downloads` watcher + SHA-256/GGUF verifier + atomic placer + unit tests | `ouros acquire list`, `ouros acquire verify <file>`, `ouros acquire watch <id>` pass unit tests including tampered-hash and path-traversal rejection. |
| **A2** | Command Center (`:8889`) **Models & Assets** API + UI modal (Hardware Fit badges, 1-click public download, Prism-style "Open in Browser" + live watcher + Drag-and-Drop) + `aq-qa` check | Live `:8889` panel renders catalog with hardware fit badges and completes a local fixture download + verify + placement end-to-end. |
| **A3** | XDG desktop handler (`ouros://acquire?...`) in Nix + "Connect Lane in Browser" OAuth launcher + Help Center (`:8890`) links | `xdg-mime query default x-scheme-handler/ouros` resolves to `ouros-acquire.desktop` on desktop hosts; `ouros qa 0` verifies handler registration. |

## 5. Rollback & Non-Goals
- **Non-Goals:** Replacing Nix for reproducible system packages; bundling proprietary weights in Git/Nix store; scraping authenticated pages headlessly.
- **Rollback:** Each slice is additive and independently revertible via `git revert`.
