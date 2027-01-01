## Objective

Reduce passive BlueZ traffic and give concurrent BLE HID and audio connections more time to recover.

## Scope

The HUD caches one GetManagedObjects snapshot for 15 seconds by default. The LE defaults are 18.75 ms maximum interval and 6 seconds supervision timeout. CI runs the regression test for changes to either file.

## Verification

```text
$ python3 scripts/testing/test-bt-hud-poll-storm.py
..
----------------------------------------------------------------------
Ran 2 tests in 0.178s

OK
```

Nix parsing, Python compilation and git diff --check exited 0. The test uses simulated BlueZ responses. Hardware validation remains pending.
