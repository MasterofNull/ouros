# FIX-BT-HUD-POLL-STORM-1

## Objective

Eliminate the 2-second `bluetoothctl` D-Bus poll storm in `scripts/system/ouros-quickshell-telemetry` via a cross-process atomic JSON cache (`XDG_RUNTIME_DIR/ouros-bt-cache.json`, 15s default TTL) and wire `--refresh-bt` in the Home Manager Quickshell HUD module after explicit Bluetooth actions. (The `bluetooth-hid-stability.nix` BLE interval defaults were already landed in `#1208`.)

## Workflow/Session IDs

- Slice: `FIX-BT-HUD-POLL-STORM-1` (PR `#1198`)
- Implementer branch: `delegate/codex-20261231-202606-j3q8o8`

## Delegation Decision

- Original implementation authored by Codex; rebased onto `origin/main` after `#1208` to preserve the unmerged `ouros-quickshell-telemetry` cross-process Bluetooth cache and Home Manager `--refresh-bt` trigger, and registered via `config/ci-checks.d/fix-bt-hud-poll-storm.json`.

## Commands Executed

```sh
python3 scripts/testing/test-bt-hud-poll-storm.py
./scripts/governance/ouros-preflight --json
```

## Validation Evidence

Independent HUD processes share an atomic JSON snapshot at `OUROS_BT_CACHE_PATH` (defaulting to `XDG_RUNTIME_DIR/ouros-bt-cache.json`), skipping file caching when `XDG_RUNTIME_DIR` is unset. Only successful parsed responses replace the cache. `test-bt-hud-poll-storm.py` verifies cache sharing across module loads, failed/malformed response handling, TTL expiry (`OUROS_BT_POLL_TTL_S`), Home Manager `--refresh-bt` wiring, and `nix-instantiate --parse` syntax checks.

```text
$ python3 scripts/testing/test-bt-hud-poll-storm.py
...
----------------------------------------------------------------------
Ran 3 tests in 0.386s

OK
```

## Rollback Plan

Revert this merge commit and rebuild Home Manager (`home-manager switch`) to restore uncached polling.

## Residual Risk

Unit tests use simulated BlueZ responses; live hardware behavior is verified on the next batched NixOS + Home Manager host switch.

## Hint Feedback

Drop-in CI registration under `config/ci-checks.d/` avoided merge conflicts on `config/ci-checks.json` during rebase onto post-`#1208` `main`.
