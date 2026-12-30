# Ouros Help Center command names

## Objective
Show canonical Ouros commands in usage examples and the CLI reference.

## Workflow/Session IDs
HELP-CENTER-OUROS-NAMING-1

## Delegation Decision
The delegated slice covers the catalog and HTTP regression test.

## Commands Executed
```sh
python3 scripts/testing/test-aq-help-center.py
python3 -m unittest scripts/testing/test-aq-help-center-sota.py
python3 scripts/governance/check-python-types.py --staged
bash scripts/governance/check-script-header-standards.sh --changed --base HEAD --head "$(git write-tree)"
bash scripts/governance/tier0.d/check-sterility-leak-guard.sh --pre-commit
git diff --cached --check
```

## Validation Evidence
```text
test-aq-help-center: ok
..
----------------------------------------------------------------------
Ran 2 tests in 0.098s

OK
PASS: python type/lint gate, 1 files, {'basedpyright': 0, 'ruff': 0} within baseline
[script-header] PASS: header standards validated (1 files checked).
[tier0.d/check-sterility-leak-guard] PASS
```

The staged diff check returned no output.

## Rollback Plan
Revert the catalog, test and evidence together.

## Residual Risk
The reference lists supported names even when the local installation lacks a launcher.

## Hint Feedback
The catalog endpoint returns metadata. Check the rendered reference through the document endpoint.
