# FIX-REPO-ORG-URL-1

## Objective
Protect canonical repository links in the README, guides and ISO.

## Workflow/Session IDs
FIX-REPO-ORG-URL-1

## Delegation Decision
The assigned delegate ran the scoped checks locally.

## Commands Executed
The transcript below includes each command.

## Validation Evidence
All five commands exited 0.

```text
$ python3 -m py_compile scripts/testing/test-ouros-repo-identity.py
$ python3 scripts/testing/test-ouros-repo-identity.py
PASS flake.nix
PASS CITATION.cff
PASS docs/INSTALL.md
PASS docs/QUICK_START.md
PASS docs/user-guides/AQ-OS-SOTA-USER-MANUAL.md
PASS docs/user-guides/quick-start.md
PASS README.md
PASS nix/iso/aqos-cosmic-iso.nix
$ python3 scripts/testing/test-licensing-option-a.py
PASS: AGPL-3.0 checksum and Ouros licensing documents
$ alejandra --check nix/iso/aqos-cosmic-iso.nix
Checking style in 1 file using 8 threads.


Congratulations! Your code complies with the Alejandra style.

👏 Special thanks to Daniel Salazar for being a sponsor of Alejandra!
$ bash scripts/governance/tier0.d/check-ci-test-coverage.sh
[tier0.d/check-ci-test-coverage] PASS (1072 tests: 989 declared, 83 exempt)
```

## Rollback Plan
Revert the slice commit.

## Residual Risk
The test checks document text. It does not verify remote availability.

## Hint Feedback
The six surfaces already used the canonical organization. The identity test now checks all six.
