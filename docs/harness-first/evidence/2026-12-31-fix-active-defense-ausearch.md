# Canary audit window

The monitor counts distinct audit IDs in the last ten minutes. It retains the last 500 seen IDs so overlapping scans only increment the cumulative count and alert for new IDs. Dashboard and HUD read cumulative `trips_total` from `status.json`. Only `window_trips` falls as events expire. The rollover test verifies two cumulative trips and one recent trip after replaying the second ID.

### python3 scripts/testing/test-active-defense-ausearch-window.py

```
..
----------------------------------------------------------------------
Ran 2 tests in 0.076s

OK
```

### python3 scripts/testing/test-active-defense-monitor.py

```
..
----------------------------------------------------------------------
Ran 2 tests in 0.080s

OK
```
