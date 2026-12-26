# Evidence — Ouros Help Center (:8890) & Onboarding Guides Refresh

- **Date:** 2026-12-26
- **Branch:** `feat/ouros-help-center-and-cli`
- **Owner / Lane:** Gemini (`Simurg@gemini`)

## Objective
Update the live Ouros Help Center (`http://127.0.0.1:8890/`, `scripts/ai/aq-help-center`), user onboarding manuals (`docs/user-guides/AQ-OS-SOTA-USER-MANUAL.md`, `docs/user-guides/quick-start.md`), and `scripts/system/ouros` command groups to reflect Ouros branding, `MasterofNull/ouros` URLs, and current `ouros` CLI workflows.

## Changes
- `scripts/ai/aq-help-center`: re-skinned to Obsidian (`#0a0c0a`), Molten Gold (`#f5c542`), and Emerald (`#10b981`) with inline Ouroboros SVG emblem; added `install-guide`, `clean-setup`, `config-reference`, and `contributing` to `DOC_MAP` while preserving backward-compatible running-instance detection.
- `docs/user-guides/AQ-OS-SOTA-USER-MANUAL.md` & `docs/user-guides/quick-start.md`: updated branding, `MasterofNull/ouros` URLs, `ouros` CLI commands, `:8889` / `:8890` loopback endpoints, and removed stale `your-org/nixos-ai-stack` and `/home/hyperd` references.
- `scripts/system/ouros`: added `host-init` and `credits` to the `Start & Learn` help group.
- `scripts/testing/test-aq-help-center.py`: added assertions for Ouros theme colors, expanded `DOC_MAP` entries, and zero stale URLs/hardcoded host paths in user guides.

## Validation
- `python3 scripts/testing/test-aq-help-center.py`: PASS
- `python3 scripts/testing/test-ouros-cli.py`: PASS
- `python3 scripts/testing/test-rsi-auto-emit.py`: PASS (5/5)
- `bash -n scripts/system/ouros`: PASS
- `scripts/governance/tier0-validation-gate.sh --pre-commit`: PASS
