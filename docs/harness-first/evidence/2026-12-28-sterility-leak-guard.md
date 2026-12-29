# Evidence: Tier-0 Sterility & Local-Identity Leak Guard (STERILITY-GUARD-1)

The six leak classes are local home paths, personal usernames, worktree or scratch paths, legacy repository paths, secrets or key material, and private LAN addresses. The first five classes apply to all added staged lines subject to exemptions. RFC-1918 and shared IPv4 ranges are scanned in documentation and text files and all --text-file inputs.

## Objective
Add a fail-closed Tier-0 staged-diff sterility and local-identity leak guard (`scripts/governance/tier0.d/check-sterility-leak-guard.sh`), wire `--text-file` checks into `scripts/ai/aq-land` preflight for PR bodies and commit messages, and ship regression tests plus an anti-pattern/golden-pattern reference doc.

## Workflow/Session IDs
- Session: `Simurg@gemini/neon-medium#29ad4a36`
- Implementer: `codex-20261228-175707-upn0i2`, `codex-20261228-182210-rxqyv0`
- Reviewer (Round 1 findings resolved): `claude-20261228-182041-ybfp5p`

## Delegation Decision
- Dispatched bounded 7-file slice to Codex per Rule 17; independent peer review routed to Sonnet via `ouros-land`.

## Commands Executed
- `bash -n scripts/governance/tier0.d/check-sterility-leak-guard.sh`
- `python3 scripts/testing/test-sterility-leak-guard.py`
- `python3 scripts/testing/test-tier0d-gate-mutation.py`
- `python3 scripts/testing/test-aq-land.py -q`
- `bash scripts/governance/tier0.d/check-sterility-leak-guard.sh --pre-commit`
- `bash scripts/governance/tier0.d/check-ci-test-coverage.sh`
- `scripts/governance/check-python-types.py --staged`

## Validation Evidence
```text
$ bash -n scripts/governance/tier0.d/check-sterility-leak-guard.sh
(exit 0)
$ python3 scripts/testing/test-sterility-leak-guard.py
PASS
$ python3 scripts/testing/test-tier0d-gate-mutation.py
gate-mutation: 58/58 passed, 0 skipped, 0 failed; 18 gates mutated here, 29 covered elsewhere
$ python3 scripts/testing/test-aq-land.py -q
Ran 212 tests in 558.496s
OK
$ bash scripts/governance/tier0.d/check-sterility-leak-guard.sh --pre-commit
[tier0.d/check-sterility-leak-guard] PASS
$ bash scripts/governance/tier0.d/check-ci-test-coverage.sh
[tier0.d/check-ci-test-coverage] PASS (1013 tests: 925 declared, 88 exempt)
$ scripts/governance/check-python-types.py --staged
PASS: python type/lint gate, 1 files, {'basedpyright': 0, 'ruff': 0} within baseline
```

## Artifacts
- `scripts/governance/tier0.d/check-sterility-leak-guard.sh`
- `scripts/ai/aq-land`
- `scripts/testing/test-sterility-leak-guard.py`
- `scripts/testing/test-tier0d-gate-mutation.py`
- `config/ci-checks.json`
- `docs/security/STERILITY-LEAK-GUARD.md`
- `docs/harness-first/evidence/2026-12-28-sterility-leak-guard.md`

## Residual Risk
- Low: regex-based detection covers the 6 documented leak classes on added staged lines and landing text; encoded or obfuscated secrets still rely on `gitleaks` and peer review.

## Rollback Plan
- Revert this slice as a single commit via `git revert <sha>`.

## Hint Feedback
- Scanner's own token-prefix definitions carry `sterility-ok` markers to avoid self-matching while preserving fail-closed enforcement on all other staged files.
