# Host headroom

## Objective

Run daily GC for generations older than five days and reclaim memory before five services reach their ceilings.

## Workflow/Session IDs

SOTA-90-HOST-HEADROOM-1 / sota-90-host-headroom

## Delegation Decision

One bounded Codex implementation with orchestrator review.

## Commands Executed

- NIX_CONFIG='warn-dirty = false' python3 scripts/testing/test-host-headroom-nix.py
- python3 scripts/testing/test-waveB1-os-kernel-mem.py
- bash scripts/testing/check-harness-first-static-gates.sh
- bash scripts/governance/check-script-header-standards.sh --changed --base origin/main --head HEAD
- bash scripts/governance/tier0.d/check-ci-test-coverage.sh
- bash scripts/governance/tier0.d/check-activation-manifest.sh

## Validation Evidence

```text
.true
.
----------------------------------------------------------------------
Ran 2 tests in 5.736s

OK
```

```text
PASS: Wave B1 static module declarations verified
PASS: boot.kernelParams verified (amd_pstate=active unique, zswap.max_pool_percent=20, zswap.shrinker_enabled=1, no tsc=unstable)
PASS: nix.settings verified (max-jobs=3, cores=4, min-free=32212254720, max-free=64424509440, extra-substituters=['https://nix-community.cachix.org'])
PASS: ManagedOOMPreference='omit' verified on ['llama-cpp', 'postgresql', 'qdrant', 'ai-hybrid-coordinator'] and llama-cpp MemorySwapMax=0
```

## Rollback Plan

Revert the slice through review and apply the previous configuration.

## Residual Risk

Live memory pressure and GC behavior require host activation. Sustained demand above a ceiling can trigger an OOM kill.

## Hint Feedback

Check the evaluated timer type before comparing calendar expressions.
