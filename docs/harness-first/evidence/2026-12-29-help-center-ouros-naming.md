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

R2 source inventory assertion before the fix and checks after the fix

```text
{'ouros-help-center', 'ouros-tickets', 'ouros-wiring-audit', 'ouros-authority-prove', 'ouros-cbom-audit', 'ouros-workspace-dispatch', 'ouros-checkpoint', 'ouros-netwatch'} is not false : ['ouros-authority-prove', 'ouros-cbom-audit', 'ouros-checkpoint', 'ouros-help-center', 'ouros-netwatch', 'ouros-tickets', 'ouros-wiring-audit', 'ouros-workspace-dispatch']
All checks passed!

...
----------------------------------------------------------------------
Ran 3 tests in 0.205s

OK

[tier0.d/check-sterility-leak-guard] PASS

0 errors, 0 warnings, 0 notes
```

## Rollback Plan
Revert the catalog, test and evidence together.

## Residual Risk
Changes to the Nix wrapper declaration syntax may require updating the parser.

## Hint Feedback
The catalog endpoint returns metadata. Check the rendered reference through the document endpoint.
