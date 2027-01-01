# Model promotion verification

## Objective

Require a successful GGUF audit before dashboard promotion and check declared hashes and remote publishers.

## Workflow/Session IDs

SOTA-90-MODEL-VERIFY-1, sota-90-crypto-weight-gate, codex-20270101-064602-rtdbiu

## Delegation Decision

One bounded Codex implementation with orchestrator review.

## Commands Executed

```sh
python3 scripts/testing/test-ouros-model-verify.py
python3 -m py_compile scripts/security/ouros-model-verify dashboard/backend/api/routes/models.py scripts/testing/test-ouros-model-verify.py
bash scripts/testing/check-harness-first-static-gates.sh
bash scripts/governance/check-script-header-standards.sh --changed --base origin/main --head HEAD
bash scripts/governance/tier0.d/check-ci-test-coverage.sh
bash scripts/governance/tier0.d/check-activation-manifest.sh
nix-instantiate --parse nix/modules/core/ouros-cli.nix
```

## Validation Evidence

Seven tests passed with real verifier subprocesses and mocked lifecycle calls. Python compilation and Nix parsing passed. CI coverage counted 1071 tests. Activation reported 58 entries, zero failures and zero warnings. Static checks passed with an empty committed diff.

## Rollback Plan

Revert the slice commit and rebuild the CLI package and dashboard together.

## Residual Risk

The file can change between audit and promotion. Deployment and live promotion await integration.

## Hint Feedback

The GGUF audit returns the digest needed for pin comparison and publisher checks.
