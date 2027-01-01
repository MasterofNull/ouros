## Objective
Promote the live oracle and disaster recovery drill to ouros commands.

## Scope
Two testing commands, their aliases, activation records and CI coverage.

## Baseline
The package installed both implementations under aq names.

## Changes
The package installs canonical scripts and links three aliases directly to them.

## Validation
The compatibility test imported both legacy modules and found their callable entry points.

## Evidence
Run python3 scripts/testing/test-consol-testing.py to reproduce the import check.

## Risks
The import check leaves live probes and package activation for deployment verification.

## Rollback
Revert the promotion commit and rebuild the CLI package.
