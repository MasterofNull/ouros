# Evidence: Slice S2 — Deduplicate and Filter Actionable Grype SARIF Results

## Date
2026-12-27

## Scope
- `scripts/security/aq-closure-scan`
- `scripts/testing/test-aq-closure-scan.py`

## Change Summary
Separates full-visibility JSON telemetry from GitHub Code Scanning SARIF alerts in `scripts/security/aq-closure-scan`:
- JSON summary (`--json`) continues to scan all severities including unfixed CVEs so zero telemetry is lost.
- SARIF output (`--sarif`) defaults to Grype `--only-fixed` (with `--include-unfixed-sarif` opt-in) and deduplicates identical `(ruleId, package)` alerts across multiple Nix store copies so a single upstream CVE is reported once instead of 2x–4x.

## Verification
- `python3 -m py_compile scripts/security/aq-closure-scan scripts/testing/test-aq-closure-scan.py` → PASS (exit 0)
- `python3 scripts/testing/test-aq-closure-scan.py` → `Ran 19 tests in 0.475s OK`

## Activation & Rollback
- Active automatically on the next `Nix Closure Vulnerability Scan` workflow run after merge.
- Pass `--include-unfixed-sarif` to restore unfixed upstream CVE entries in SARIF output, or `git revert` to roll back.
