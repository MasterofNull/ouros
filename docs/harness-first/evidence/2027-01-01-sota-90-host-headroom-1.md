# Host headroom

## Objective

Run daily GC for generations older than five days and reclaim memory before five services reach their ceilings.

## Workflow/Session IDs

SOTA-90-HOST-HEADROOM-1 / sota-90-host-headroom

## Delegation Decision

One bounded Codex implementation with orchestrator review.

## Commands Executed

- python3 scripts/testing/test-host-headroom-nix.py
- bash scripts/testing/check-harness-first-static-gates.sh
- bash scripts/governance/check-script-header-standards.sh --changed --base origin/main --head HEAD
- bash scripts/governance/tier0.d/check-ci-test-coverage.sh
- bash scripts/governance/tier0.d/check-activation-manifest.sh

## Validation Evidence

Both Python tests passed. Nix evaluated the daily timer as a singleton list and returned true for both memory settings on all five units.

## Rollback Plan

Revert the slice through review and apply the previous configuration.

## Residual Risk

Live memory pressure and GC behavior require host activation. Sustained demand above a ceiling can trigger an OOM kill.

## Hint Feedback

Check the evaluated timer type before comparing calendar expressions.
