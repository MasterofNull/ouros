## Slice

CI merge queue 1

## Summary

Five workflows supply 12 of the 13 required checks. GitHub CodeQL default setup supplies Analyze (python). We will confirm it on the first live merge-queue entry. Script header validation uses the group base SHA when the PR base SHA is absent.

## Files Changed

- .github/workflows/test.yml
- .github/workflows/tests-legacy.yml
- .github/workflows/gitleaks.yml
- .github/workflows/security.yml
- .github/workflows/review-disposition.yml
- scripts/governance/check-review-disposition.py
- scripts/governance/check-pr-body-format.py
- scripts/testing/test-review-disposition-check.py
- scripts/testing/test-security-nix-closure-scan.py
- scripts/testing/test-closure-changes-filter.py
- docs/harness-first/evidence/2026-12-30-ci-merge-queue-1.md

## Verification

```text
python3 -m unittest scripts/testing/test-review-disposition-check.py
........................./nix/store/y3jxvficjq2rpxvbfn49sbhb2amrlpvr-python3-3.14.10-env/lib/python3.14/tempfile.py:538: ResourceWarning: Implicitly cleaning up <HTTPError 404: 'Not Found'>
  _warnings.warn(self.warn_message, ResourceWarning)
/nix/store/y3jxvficjq2rpxvbfn49sbhb2amrlpvr-python3-3.14.10-env/lib/python3.14/unittest/case.py:615: ResourceWarning: unclosed <socket.socket fd=3, family=2, type=1, proto=0, laddr=('127.0.0.1', 35101)>
  result = method()
ResourceWarning: Enable tracemalloc to get the object allocation traceback
.................................
----------------------------------------------------------------------
Ran 58 tests in 14.410s

OK
review rebound: PR diff unchanged
review rebound: PR diff unchanged
exit 0

python3 -m unittest scripts/testing/test-security-nix-closure-scan.py
.......
----------------------------------------------------------------------
Ran 7 tests in 0.001s

OK
exit 0

python3 -m unittest scripts/testing/test-closure-changes-filter.py
..
----------------------------------------------------------------------
Ran 2 tests in 0.422s

OK
exit 0

python3 -c 'import yaml, pathlib; print([p.stem for p in map(pathlib.Path, ".github/workflows/test.yml .github/workflows/tests-legacy.yml .github/workflows/gitleaks.yml .github/workflows/security.yml .github/workflows/review-disposition.yml".split()) if "merge_group" in yaml.safe_load(p.read_text())[True]])'
['test', 'tests-legacy', 'gitleaks', 'security', 'review-disposition']
exit 0

./scripts/governance/repo-structure-lint.sh --all
[repo-structure] PASS: structure policy checks passed (all).
exit 0
```

- CodeQL default setup — Analyze (python)

PR author checks run before queue entry. Groups use warn-only expiry and scan if the base is missing.

## Risks and Mitigations

Queue entry depends on the required PR review check running from main. The pull_request_target check gates entry before queueing. After entry, merge_group only checks the base ref and does not re-read the PR body or disposition. Any body edit on an open PR triggers a new pull_request_target edited run.

## Wiring Contract

GitHub dispatches merge_group to all five workflows. The review workflow checks the target through merge_group.base_ref. Both PR checks run on pull_request_target.

## Rollback

Pause queue intake and revert this slice.

## Follow-ups

Confirm all 13 required checks report on a live queue entry.
