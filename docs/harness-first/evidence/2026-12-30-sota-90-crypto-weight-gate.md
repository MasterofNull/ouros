## Objective

Block GGUF promotion before registry writes when verification fails.

## Workflow/Session IDs

sota-90-crypto-weight-gate · codex-20261230-172009-cp63ib

## Delegation Decision

One headless slice covered adoption, tests, CI registration and evidence. The orchestrator owns integration.

## Commands Executed

    python3 scripts/testing/test-aq-model-adopt-weight-gate.py
    bash scripts/governance/tier0.d/check-ci-test-coverage.sh
    bash scripts/governance/check-script-header-standards.sh
    python3 -m py_compile scripts/ai/aq-model-adopt scripts/testing/test-aq-model-adopt-weight-gate.py

## Validation Evidence

```
......
----------------------------------------------------------------------
Ran 6 tests in 0.012s

OK
[tier0.d/check-ci-test-coverage] PASS (1055 tests: 967 declared, 88 exempt)
[script-header] PASS: header standards validated (1 files checked).
```

Compilation exited zero. The refusal test validated the canary receipt and checked registry bytes.

## Rollback Plan

Revert the slice together with both CI entries. Pause promotions during rollback.

## Residual Risk

ouros-model-verify ships in a separate slice. Until merged, the standalone KV parser scans chat templates throughout GGUF v2 and v3 metadata for known indicators. It cannot authenticate weights or detect every obfuscation. Tests simulated the subcommand verifier.

## Hint Feedback

The referenced verifier uses audit-gguf --file PATH --json. The adapter retries with that syntax on an argparse invalid-choice error listing audit-gguf.
