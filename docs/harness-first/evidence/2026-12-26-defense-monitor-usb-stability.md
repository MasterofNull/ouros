# Defense monitor and USB stability

## Objective

Exclude loopback probes from SSH trap alerts and keep desktop USB hubs powered.

## Scope

The monitor tracks external counts and trapped seconds by IP. The first sweep establishes a baseline. Desktop NixOS disables USB autosuspend and sets hub power control to on. Hardware behavior awaits activation.

## Commands Executed

```sh
python3 scripts/testing/test-active-defense-monitor.py
python3 scripts/testing/test-ci-checks-manifest.py
ruff check scripts/security/aq-active-defense-monitor.py scripts/testing/test-active-defense-monitor.py
basedpyright scripts/security/aq-active-defense-monitor.py scripts/testing/test-active-defense-monitor.py
python3 -m py_compile scripts/security/aq-active-defense-monitor.py scripts/testing/test-active-defense-monitor.py
bash scripts/governance/check-script-header-standards.sh --changed --base origin/main --head HEAD
```

## Validation Evidence

Before the fix, the regression test reported

```
FF
FAIL: test_sweeps (__main__.Defense.test_sweeps)
AssertionError: None != 4
FAIL: test_usb (__main__.Defense.test_usb)
    self.assertIn("usbcore.autosuspend=-1", policy)
```

After the fix, synthetic sweeps and the USB declaration test passed.

```
..
----------------------------------------------------------------------
Ran 2 tests in 0.032s

OK
PASS test_changed_selection
PASS test_ci_true_missing_tool_fails
PASS test_coverage
PASS test_coverage_missing_paths
PASS test_diff_failure_runs_all
PASS test_missing_tool_warns_and_fail_exits_nonzero
PASS test_no_duplicate_json_keys
PASS test_only_unknown_fails
PASS test_schema
All checks passed!
0 errors, 0 warnings, 0 notes
```

Python compilation exited successfully.
