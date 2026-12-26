# Evidence — Dashboard AppArmor Storm & `osi-layered` (87.4.1) Fix

- **Date:** 2026-12-26
- **Branch:** `fix/dashboard-apparmor-storm-and-osi`
- **Owner / Lane:** Gemini (`Simurg@gemini`)

## Objective
Stop the recurring `command-center-dashboard-api` AppArmor denial storm (`CRITICAL SECURITY_VIOLATION` admitted every few minutes in `ai-oncalld`) and clear `attn-e717e5e8245948e0` (`Dashboard probe degraded: osi-layered` / `87.4.1`).

## Root Cause
Live kernel AVC logs and `ai-oncalld` triage confirmed three recurring denials inside `profile command-center-dashboard-api`:
1. `psutil` `/proc/@{pids}/fd/` scans triggered `AVC apparmor="DENIED" operation="ptrace" requested_mask="read" peer="mcp-playwright"` every ~1.5s because only `ptrace read peer=unconfined,` was present.
2. Dashboard telemetry reads of `/var/lib/llama-cpp/kv-cache/` were denied every ~5s.
3. `aq-maint-brief --json --offline` (`87.4.1` `osi-layered`) failed inside the confined dashboard (`rc=1`) because `/var/lib/ai-stack/maintenance/` was not readable.

## Changes
- `nix/modules/services/mcp-servers.nix` (`security.apparmor.policies."command-center-dashboard-api"`):
  - Added `deny ptrace (read) peer=mcp-*,` and `deny ptrace (read) peer=ai-*,` (explicit quiet deny for confined sibling profiles; preserves `ptrace read peer=unconfined,`).
  - Added read-only `/var/lib/llama-cpp/kv-cache/{,**} r,` and `/var/lib/ai-stack/maintenance/{,**} r,`.
- `scripts/testing/test-dashboard-safe-osi-layered.py`: added regression test asserting all 6 rules exist in `command-center-dashboard-api`.

## Validation
- `nix fmt -- --ci nix/modules/services/mcp-servers.nix`: PASS
- `python3 scripts/testing/test-dashboard-safe-osi-layered.py`: PASS
- `ruff check` & `basedpyright`: PASS
- `scripts/governance/tier0-validation-gate.sh --pre-commit`: PASS
