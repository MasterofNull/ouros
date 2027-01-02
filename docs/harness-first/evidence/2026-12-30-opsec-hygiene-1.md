## Objective
Remove URL trackers, wrap metadata tools and generate local RPZ records offline.

## Workflow/Session IDs
OPSEC-HYGIENE-1 / codex-20261230-023936-zo490h

## Delegation Decision
Single bounded implementation with integration review assigned to the orchestrator.

## Commands Executed
```
python3 scripts/testing/test-ouros-sanitize.py
ruff check scripts/security/ouros-sanitize scripts/testing/test-ouros-sanitize.py
python3 -m py_compile scripts/security/ouros-sanitize scripts/testing/test-ouros-sanitize.py
bash -n scripts/system/ouros
nix fmt -- --fail-on-change nix/modules/core/ouros-cli.nix
```

## Validation Evidence
PDFs identified by suffix or magic bytes exit 2 before ExifTool runs, including after mat2 fails. ExifTool writes reversible incremental updates. Safe PDF scrubbing requires mat2. RPZ uses epoch seconds for the SOA serial.

With the new tests on baseline `2f6c2a6cf`, both PDF tests recorded ExifTool calls and the serial check found 1. Three of seven tests failed.

```text
$ python3 scripts/testing/test-ouros-sanitize.py
.......
----------------------------------------------------------------------
Ran 7 tests in 0.750s

OK
```

## Rollback Plan
Back up originals before scrubbing. The ouros-sanitize file command edits in place without automatic backups. Revert the slice and restore originals from your backups.

## Residual Risk
Metadata coverage depends on tool and format. Live metadata removal and Unbound loading remain untested.

## Hint Feedback
Preserve raw query fields and validate DNS labels before emitting relative owners.
