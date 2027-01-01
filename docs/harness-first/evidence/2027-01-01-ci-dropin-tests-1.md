# CI-DROPIN-TESTS-1

## Objective
Merge sorted CI fragments in run-ci-checks.sh, check-ci-test-coverage.sh and run-test-group.py.

## Workflow/Session IDs
CI-DROPIN-TESTS-1 R3, codex-20270101-120110-qsq73u.

## Delegation Decision
The delegated slice includes both temporary repository fixtures because the runners import a shared loader.

## Commands Executed
Ran py_compile, bash -n, test-ci-checks-dropin.py, test-run-test-group-state-isolation.py, test-ci-merge-parity.py, check-ci-test-coverage.sh and check-activation-manifest.sh.

## Validation Evidence
Syntax passed. The probes covered listing, coverage, both execution outcomes and four invalid inputs. State isolation passed. All nine merge parity cases passed. Coverage counted 990 declared and 83 exempt tests. Activation reported 58 entries, zero failures and zero warnings.

## Rollback Plan
Revert the slice commit together with the fragment and its regression test.

## Residual Risk
Consumers that read the base JSON directly require separate integration.

## Hint Feedback
Copy the loader alongside clean_git_env.py when constructing isolated runner fixtures.
