# Ouros Repository Rename & Canonical Identity (`MasterofNull/ouros`)

## Pre-Fix Failure Evidence (against `origin/main`)

Running `scripts/testing/test-ouros-repo-identity.py` against `origin/main` before updating the core repository identity files fails:
```text
Traceback (most recent call last):
  File "scripts/testing/test-ouros-repo-identity.py", line 26, in <module>
  File "scripts/testing/test-ouros-repo-identity.py", line 21, in main
AssertionError: expected 'Ouros' in flake.nix
```

## Post-Fix Validation Evidence

```text
$ python3 scripts/testing/test-ouros-repo-identity.py
PASS flake.nix
PASS CITATION.cff
PASS README.md
PASS nix/iso/aqos-cosmic-iso.nix

$ ruff check scripts/testing/test-ouros-repo-identity.py
All checks passed!

$ basedpyright scripts/testing/test-ouros-repo-identity.py
0 errors, 0 warnings, 0 notes

$ nix fmt -- --ci flake.nix nix/iso/aqos-cosmic-iso.nix
traversed 2 files
emitted 2 files for processing
formatted 2 files (0 changed) in 602ms
```
