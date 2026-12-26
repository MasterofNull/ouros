# Evidence — Grype Ignore Expiry Cleanup (Prune Fixed/Dead Entries)

- **Date:** 2026-12-26
- **Branch:** `fix/grype-ignore-expiry-cleanup`
- **Owner / Lane:** Gemini (`Simurg@gemini`)

## Objective
Clear all 62 expired `.grype.yaml` ignores blocking `Security Audit & Vulnerability Scan` (`Nix Closure Vulnerability Scan` / `tier0.d/check-grype-ignore-expiry --maintenance`) on `main`.

## Live Closure Verification
Verified against `/run/current-system` (`nix-store -qR /run/current-system`):
- `ffmpeg-9.0.2` & `ffmpeg-headless-9.0.2` (zero `ffmpeg-8.1.3` derivations in closure)
- `sqlite-3.54.1` (zero `sqlite-3.53.3` derivations; all 5 CVEs fixed in `3.54.0`)
- `harfbuzz-14.5.1` (zero `harfbuzz-13.2.1` derivations in closure)

## Changes
- `.grype.yaml`:
  - **Pruned 55 dead/fixed ignore rules**: 48 `ffmpeg 8.1.3` entries (replaced by `ffmpeg 9.0.2`), 5 `sqlite 3.53.3` entries (fixed in `3.54.1`), and 2 `harfbuzz 13.2.1` entries (replaced by `harfbuzz 14.5.1`).
  - **Renewed 7 verified active ignore rules** to `expires=2027-02-15`: 5 unscoped `ffmpeg` CVEs (`CVE-2026-107696`, `CVE-2026-107675..107678`, still "through 9.0.2" with `aq-transcribe` blocking network protocols via `-protocol_whitelist file,pipe`) and 2 `harfbuzz 14.5.1` CVEs (`CVE-2026-113679`, `CVE-2026-113680`, experimental WASM shaper not compiled in nixpkgs).

## Pre-Fix Failure Evidence
```text
$ bash scripts/governance/tier0.d/check-grype-ignore-expiry.sh --maintenance
[tier0.d/check-grype-ignore-expiry] FAIL: expired: CVE-2026-52295 (expired 2026-12-14)
... (62 expired entries total)
```

## Post-Fix Validation
```text
$ bash scripts/governance/tier0.d/check-grype-ignore-expiry.sh --maintenance
[tier0.d/check-grype-ignore-expiry] PASS (--maintenance, 67 ignores, 0 warned)
```
