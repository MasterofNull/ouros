# Evidence: Sterility Guard Hotfix (test-aq-update + nix/home Anchor)

## Objective
Fix two immediate follow-ups from PR #1096 (`STERILITY-GUARD-1`):
1. `scripts/ai/aq-land` calling `self._sterilize_generated_line` on `types.SimpleNamespace` stubs in `scripts/testing/test-aq-update.py`, plus removing the personal host identifier in `scripts/maintenance/aq-update:244`.
2. Left-anchoring `/home/` and `/Users/` in `scripts/governance/tier0.d/check-sterility-leak-guard.sh` so repo-relative paths (`nix/home/base.nix`, `docs/home/guide.md`) are not flagged as `local_home_path`.

## Validation Evidence
```text
$ bash -n scripts/governance/tier0.d/check-sterility-leak-guard.sh
(exit 0)
$ python3 scripts/testing/test-sterility-leak-guard.py
PASS
$ python3 scripts/testing/test-aq-update.py
41/41 passed (SKIP counts as passed; see SKIP lines)
$ bash scripts/governance/tier0.d/check-sterility-leak-guard.sh --pre-commit
[tier0.d/check-sterility-leak-guard] PASS
$ scripts/governance/check-python-types.py --staged
PASS: python type/lint gate, 1 files, {'basedpyright': 0, 'ruff': 0} within baseline
```

## Rollback Plan
- Revert this single commit via `git revert <sha>`.
