# CodeQL Wave 3 — Eliminate Final 7 Source-Code Scanning Alerts (Slice S1)

## Objective

Eliminate all 7 remaining GitHub CodeQL source-code scanning alerts on `main`:
- 6 HIGH `py/clear-text-logging-sensitive-data` alerts across `scripts/ai/aq-provision-signer-key` (#3159/#4048/#4049), `scripts/governance/check-review-disposition.py` (#4050), and `scripts/security/aq-cred-radar` (#4147/#4148).
- 1 MEDIUM `js/functionality-from-untrusted-source` alert in `templates/vscode/max-ss.cyberpunk-1.2.14-universal/index.html` (#3146).

## Workflow/Session IDs

- Session: `Simurg@gemini/neon-medium#29ad4a36`
- Base commit: `09980b1b9` (`origin/main`)
- Source slice: `e39b3585b` (Slice S1, Codex implementer)

## Delegation Decision

Cherry-picked Slice S1 into a bounded 5-file PR off `origin/main` so all 7 remaining CodeQL alerts land immediately in 1 review round, superseding PR #1067.

## Commands Executed

- `python3 -m py_compile scripts/ai/aq-provision-signer-key scripts/governance/check-review-disposition.py scripts/security/aq-cred-radar`
- `scripts/governance/tier0-validation-gate.sh --pre-commit`

## Validation Evidence

- `py_compile`: exit 0
- `tier0-validation-gate.sh --pre-commit`: PASS
- All tainted prints replaced with static constant category messages; remote unverified CDN scripts removed from the VS Code template.

## Rollback Plan

`git revert <merge-sha>` restores the prior logging strings and template script tags with zero schema or runtime state impact.

## Residual Risk

Low — static constant log messages preserve exit codes and JSON status fields with GitHub verification pending.

## Hint Feedback

Bounded 4–5 file security PRs avoid multi-round review bottlenecks and allow GitHub Code Scanning to verify the fixes after merge.

## S1 review follow-up

```text
$ python3 scripts/testing/test-kernel-containment-and-cred-radar.py
.....
----------------------------------------------------------------------
Ran 5 tests in 0.962s

OK

$ python3 scripts/testing/test-review-disposition-check.py
----------------------------------------------------------------------
Ran 55 tests in 10.296s

OK

$ python3 scripts/ai/aq-provision-signer-key --secret-name fixture --allowlist docs/harness-first/evidence/2026-12-27-codeql-slice-s1.md --sops-file docs/harness-first/evidence/2026-12-27-codeql-slice-s1.md --key-id fixture-id --dry-run
  SOPS file: docs/harness-first/evidence/2026-12-27-codeql-slice-s1.md
  Allowlist: docs/harness-first/evidence/2026-12-27-codeql-slice-s1.md
  Key ID: fixture-id
  Public key: generated during provisioning
[dry-run] would generate an Ed25519 keypair and update SOPS.
[dry-run] would set the public key in the allowlist.
```

Python compilation passed. Ruff reported 34 findings with identical counts per file and rule on HEAD. Basedpyright reported four errors in the signer usage hook and optional key ID handling.

## Review corrections

CodeQL verification completes on GitHub after merge. No local CodeQL run was performed.

The radar reports fixed reasons with numeric and UTC metadata. The review gate reports specific failures and uses a validated SHA prefix for intermediate revocations. The VS Code template no longer loads the noscript tracking image.

- `python3 scripts/testing/test-kernel-containment-and-cred-radar.py` passed 5/5.
- `python3 scripts/testing/test-cred-radar.py` passed 5/5.
- `python3 scripts/testing/test-review-disposition-check.py` passed 55/55 after correcting three diagnostic regressions. Python emitted HTTP cleanup and socket ResourceWarnings.
