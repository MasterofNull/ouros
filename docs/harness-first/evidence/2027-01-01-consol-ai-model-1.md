# CONSOL-AI-MODEL-1

## Objective

Promote the benchmark, adoption, cache warmup and package upgrade commands to the ouros namespace.

## Scope

Four Python entrypoints, compatibility shims, Nix installation, activation references and CI coverage.

## Evidence

The Nix installation links each legacy command to its canonical executable. The warmup wrapper retains its grounding environment. The authority registry contains no matching command references.

## Validation

Run the following checks against the candidate commit.

- python3 scripts/testing/test-consol-ai-model.py
- python3 scripts/testing/test-aq-usage-logging.py
- bash scripts/governance/tier0.d/check-ci-test-coverage.sh
- bash scripts/governance/tier0.d/check-activation-manifest.sh
- bash scripts/governance/tier0.d/check-contracts.sh --ci

## Results

The regression test compares help output for each pair and checks alias direction. The delegation ledger records measured results.

## Limitations

Help checks cover argument parsing. Host activation requires deployment.

## Rollback

Revert the migration commit as a unit.
