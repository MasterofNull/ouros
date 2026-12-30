# FIX-PRSI-PATH-LIMIT-1

## Scope

PRSI incident dispatch on 2026-12-30.

## Problem

The path unit reported `unit-start-limit-hit`.

## Root cause

Rapid updates to `rsi-incidents.new` can exhaust the service start allowance.

## Change

The service sets `StartLimitIntervalSec = 0` and the path sets `TriggerLimitIntervalSec = 0`.

## Regression test

Run `python3 scripts/testing/test-prsi-dispatch-path-unit.py`.

## Before

Both unit assertions failed on the base revision. The runner reported `FAILED (failures=2)`.

## After

The runner reported `Ran 1 test` and `OK`. Ruff, Python compilation, Nix parsing and formatting passed.

## Limitations

These checks cover declarations. Live activation remains pending.
