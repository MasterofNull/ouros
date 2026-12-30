## Objective

Require sandboxed builds without fallback, signed substitutions and full workflow SHA pins.

## Workflow/Session IDs

SUPPLY-CHAIN-1 / codex-20261230-030435-f147z1

## Delegation Decision

Bounded implementation with integration review assigned to the orchestrator.

## Commands Executed

```sh
python3 scripts/testing/test-supply-chain-hardening.py
ruff check scripts/testing/test-supply-chain-hardening.py
python3 -m py_compile scripts/testing/test-supply-chain-hardening.py
nix-instantiate --parse nix/modules/core/base.nix >/dev/null
nix fmt -- --fail-on-change nix/modules/core/base.nix
```

## Validation Evidence

Against origin/main, the settings test read the baseline module through a patched Path.read_text.

```text
FAIL: test_nix_supply_chain_settings (<run_path>.SupplyChain.test_nix_supply_chain_settings) (setting='sandbox = lib.mkForce true;')
FAIL: test_nix_supply_chain_settings (<run_path>.SupplyChain.test_nix_supply_chain_settings) (setting='sandbox-fallback = lib.mkForce false;')
FAILED (failures=2)
```

After

```text
..
----------------------------------------------------------------------
Ran 2 tests in 0.018s

OK
```

All checks passed!
Python compilation and Nix parsing exited 0.
formatted 1 files (0 changed) in 42ms

## Rollback Plan

Revert the three-file update and reevaluate the host configuration.

## Residual Risk

The offline scan covers line-based workflow syntax. Runtime enforcement remains unverified.

## Hint Feedback

All three settings use lib.mkForce. The Phase 11.2.2 signature comment is restored.
