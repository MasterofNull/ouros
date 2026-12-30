## Objective

Require sandboxed builds without fallback, signed substitutions and full workflow SHA pins.

## Workflow/Session IDs

SUPPLY-CHAIN-1 / codex-20261230-030135-2wl52j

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

Before (selected output)

```text
.FFF
FAIL: test_nix_supply_chain_settings (__main__.SupplyChain.test_nix_supply_chain_settings) (setting='sandbox = true;')
FAIL: test_nix_supply_chain_settings (__main__.SupplyChain.test_nix_supply_chain_settings) (setting='sandbox-fallback = false;')
FAIL: test_nix_supply_chain_settings (__main__.SupplyChain.test_nix_supply_chain_settings) (setting='require-sigs = true;')
Ran 2 tests in 0.017s
FAILED (failures=3)
```

After

```text
..
----------------------------------------------------------------------
Ran 2 tests in 0.053s

OK
```

Ruff, compilation and parsing passed. Formatting reported 0 changed. Both tests-aq arrays contain the test.

## Rollback Plan

Revert the four-file slice together and reevaluate the host configuration.

## Residual Risk

The literal signature assignment replaces lib.mkForce true. Conflicting host definitions can cause evaluation errors. The offline scan covers line-based workflow syntax. Runtime enforcement remains unverified.

## Hint Feedback

The baseline signature failure reflects assignment syntax. Signature verification was already forced.
