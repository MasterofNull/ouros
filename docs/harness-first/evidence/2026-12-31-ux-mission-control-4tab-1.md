## Objective
Route Mission Control to dashboard lenses and retain the newest inspector event.

## Workflow/Session IDs
UX-MISSION-CONTROL-4TAB-1 / codex-20270101-063830-jz3rg3

## Delegation Decision
Bounded review fixes with orchestrator integration.

## Commands Executed
`python3 scripts/testing/test-ux-mission-control-4tab.py`

`node --check assets/dashboard.js`

`bash scripts/testing/check-harness-first-static-gates.sh`

`bash scripts/governance/check-script-header-standards.sh --changed --base origin/main --head HEAD`

`bash scripts/governance/tier0.d/check-ci-test-coverage.sh`

`bash scripts/governance/tier0.d/check-activation-manifest.sh`

## Validation Evidence

`python3 scripts/testing/test-ux-design-tokens.py`

```text
PASS OKLCH tokens
PASS Ctrl+K and Cmd+K without external calls
PASS shared assets in dashboard.html
PASS shared assets in scripts/ai/aq-help-center
PASS Help Center asset routes
PASS dialog hotkey isolation
```

`python3 scripts/testing/test-ux-mission-control-4tab.py`

```text
...
----------------------------------------------------------------------
Ran 3 tests in 0.138s

OK
```

Navigation test on `git show 8281fb036:dashboard.html` (panel-overview), followed by the suite on HEAD.

```text
F
======================================================================
FAIL: test_navigation (<run_path>.MissionControl.test_navigation)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "scripts/testing/test-ux-mission-control-4tab.py", line 37, in test_navigation
    self.assertEqual(sorted(nested), [], "Controls inside a panel")
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: Lists differ: ['dialog', 'nav'] != []

First list contains 2 additional elements.
First extra element 0:
'dialog'

- ['dialog', 'nav']
+ [] : Controls inside a panel

----------------------------------------------------------------------
Ran 1 test in 0.038s

FAILED (failures=1)
...
----------------------------------------------------------------------
Ran 3 tests in 0.158s

OK
```

```text
node --check exited 0
Ran 3 tests in 0.123s
OK
PASS: harness-first static gates complete
[script-header] PASS: header standards validated (1 files checked).
[tier0.d/check-ci-test-coverage] PASS (1072 tests: 989 declared, 83 exempt)
[activation-manifest] 58 entries, 0 fail, 0 warn
```

## Rollback Plan
Revert the amended commit.

## Residual Risk
Node exercises mocked DOM interactions. Browser rendering remains unverified.

## Hint Feedback
Replay newest-first events to catch stale inspector selections.
