## Objective

Optionally bound silent blocking Gemini calls and flag dead fleet workers for issue #1263.

## Workflow/Session IDs

FIX-GEMINI-HEADLESS-STALL-WATCHDOG-1, codex-20270101-232501-hxdz7w

## Delegation Decision

The assigned worker used the existing process group helpers and a local sleeping stub.

## Commands Executed

- `bash -n scripts/ai/delegate-to-gemini`
- `python3 -m py_compile scripts/ai/aq-fleet-monitor scripts/testing/test-gemini-stall-watchdog.py`
- `python3 scripts/testing/test-gemini-stall-watchdog.py`
- `python3 scripts/governance/ouros-preflight --json`

## Validation Evidence

Before and after R2, the command was

```sh
python3 scripts/testing/test-gemini-stall-watchdog.py 2>&1 | sed 's|File ".*/scripts/|File "scripts/|' | cut -c1-130
```

Before

```
FFFF
======================================================================
FAIL: test_buffered (__main__.Watchdog.test_buffered)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "scripts/testing/test-gemini-stall-w
    self.run_group(None)
    ~~~~~~~~~~~~~~^^^^^^
  File "scripts/testing/test-gemini-stall-w
    self.assertEqual(result.returncode, 0)
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^
AssertionError: 124 != 0

======================================================================
FAIL: test_dead_pid (__main__.Watchdog.test_dead_pid)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "scripts/testing/test-gemini-stall-w
    self.assertEqual(namespace["display_status"](record), "failed")
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: 'FAILED (dead pid)' != 'failed'
- FAILED (dead pid)
+ failed


======================================================================
FAIL: test_silent_group (__main__.Watchdog.test_silent_group)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "scripts/testing/test-gemini-stall-w
    self.run_group("2")
    ~~~~~~~~~~~~~~^^^^^
  File "scripts/testing/test-gemini-stall-w
    self.assertNotIn("GEMINI_LANE_UNAVAILABLE", log.read_text())
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: 'GEMINI_LANE_UNAVAILABLE' unexpectedly found in 'GEMINI_LANE_UNAVAILABLE: zero-output stall timeout after 2s
'

======================================================================
FAIL: test_wait_pid (__main__.Watchdog.test_wait_pid)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "scripts/testing/test-gemini-stall-w
    self.assertIn('registry_append "$id" "$prompt" "$rel_output" "$wait_pid"', source)
    ~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: 'registry_append "$id" "$prompt" "$rel_output" "$wait_pid"' not found in '#!/usr/bin/env bash
# delegate-to-gemin

----------------------------------------------------------------------
Ran 4 tests in 2.594s

FAILED (failures=4)
```

After

```
....
----------------------------------------------------------------------
Ran 4 tests in 4.220s

OK
```

## Rollback Plan

Revert the slice commit. Set GEMINI_FIRST_BYTE_TIMEOUT_SECS to 0 to disable the watchdog alone.

## Residual Risk

Any output byte ends monitoring. A reused PID may appear active. Tests exercised extracted code with local processes.

## Hint Feedback

Use symbol boundaries for the blocking branch.
