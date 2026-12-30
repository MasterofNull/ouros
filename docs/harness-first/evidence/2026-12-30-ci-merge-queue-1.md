## Slice
CI-MERGE-QUEUE-1 R6

## Summary
Live merge_group run 52857228977 reported startup_failure with pull_request_target and merge_group combined. The dedicated workflow isolates the queue check.

## Files Changed
- .github/workflows/test.yml
- .github/workflows/tests-legacy.yml
- .github/workflows/gitleaks.yml
- .github/workflows/security.yml
- .github/workflows/review-disposition-merge-group.yml
- scripts/testing/test-security-nix-closure-scan.py
- scripts/testing/test-closure-changes-filter.py
- docs/harness-first/evidence/2026-12-30-ci-merge-queue-1.md

- scripts/testing/test-security-workflow-grype-expiry-mode.py

## Verification
Before applying the workflow changes, both updated security suites failed as expected using security.yml from origin/main in memory. The merge group fixture now checks HEAD~2 through HEAD with a documentation-only tip.

```text
.F
======================================================================
FAIL: test_workflow (baseline_test.GrypeExpiryTest.test_workflow)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "scripts/testing/test-security-workflow-grype-expiry-mode.py", line 30, in test_workflow
    check_workflow((ROOT / ".github/workflows/security.yml").read_text())
    ^^^^^^^^^^^^^^^^^^^^^^^^
  File "scripts/testing/test-security-workflow-grype-expiry-mode.py", line 25, in check_workflow
    raise AssertionError(f"Expected event-specific Grype gates, found {routes!r}")
AssertionError: Expected event-specific Grype gates, found [("github.event_name == 'pull_request'", 'scripts/governance/tier0.d/check-grype-ignore-expiry.sh --pre-commit'), ("github.event_name != 'pull_request'", 'scripts/governance/run-ci-checks.sh --all --only grype-ignore-expiry')]

----------------------------------------------------------------------
Ran 2 tests in 0.478s

FAILED (failures=1)
.F.....
======================================================================
FAIL: test_closure_changes_gate (baseline_test.NixClosureScanJob.test_closure_changes_gate)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "scripts/testing/test-security-nix-closure-scan.py", line 62, in test_closure_changes_gate
    self.assertIn('echo "scan=true" >> "$GITHUB_OUTPUT"', run.split("exit 0")[0])
    ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: 'if [ "$EVENT" = "pull_request" ]; then' not found in 'set -euo pipefail\nif [ "$EVENT" != "pull_request" ]; then\n  echo "scan=true" >> "$GITHUB_OUTPUT"\n  echo "event=$EVENT: always scan"\n  '

----------------------------------------------------------------------
Ran 7 tests in 0.005s

FAILED (failures=1)
```

Current worktree

```text
$ python3 -m unittest scripts/testing/test-security-workflow-grype-expiry-mode.py
..
----------------------------------------------------------------------
Ran 2 tests in 0.336s

OK
exit 0
$ python3 -m unittest scripts/testing/test-security-nix-closure-scan.py
.......
----------------------------------------------------------------------
Ran 7 tests in 0.002s

OK
exit 0
$ python3 -m unittest scripts/testing/test-closure-changes-filter.py
..
----------------------------------------------------------------------
Ran 2 tests in 0.480s

OK
exit 0
$ python3 -m unittest scripts/testing/test-review-disposition-check.py
......................./nix/store/y3jxvficjq2rpxvbfn49sbhb2amrlpvr-python3-3.14.10-env/lib/python3.14/tempfile.py:538: ResourceWarning: Implicitly cleaning up <HTTPError 404: 'Not Found'>
  _warnings.warn(self.warn_message, ResourceWarning)
/nix/store/y3jxvficjq2rpxvbfn49sbhb2amrlpvr-python3-3.14.10-env/lib/python3.14/unittest/case.py:615: ResourceWarning: unclosed <socket.socket fd=3, family=2, type=1, proto=0, laddr=('127.0.0.1', 35027)>
  result = method()
ResourceWarning: Enable tracemalloc to get the object allocation traceback
................................
----------------------------------------------------------------------
Ran 55 tests in 20.985s

OK
exit 0
```

## Risks and Mitigations
The queue check relies on prior PR review. The existing pull_request_target gate remains intact. Unexpected base refs fail.

## Wiring Contract
GitHub checks_requested on merge_group triggers review-disposition with read-only contents access. The job checks the event base ref against refs/heads/main.

## Rollback
Revert the R6 patch before queue activation.

## Follow-ups
Verify the required context on the next live merge group.
GitHub CodeQL default setup manages Analyze (python) outside .github/workflows/. Verify it on the first clean merge_group run.
