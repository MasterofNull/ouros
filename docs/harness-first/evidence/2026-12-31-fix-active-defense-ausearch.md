# Canary audit window

The monitor counts distinct audit IDs in the last ten minutes. It retains all distinct IDs from the current window in `canary_seen_ids` without a count limit, preserving the previous list when the scan returns no IDs, so overlapping scans only increment the cumulative count and alert for new IDs. Dashboard and HUD read cumulative `trips_total` from `status.json`. Only `window_trips` falls as events expire. The rollover test verifies two cumulative trips and one recent trip after replaying the second ID.

### python3 scripts/testing/test-active-defense-ausearch-window.py

```
...
----------------------------------------------------------------------
Ran 3 tests in 0.047s

OK
```

### python3 scripts/testing/test-active-defense-monitor.py

```
..
----------------------------------------------------------------------
Ran 2 tests in 0.045s

OK
```
