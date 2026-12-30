## Slice

WEIGHT-PROVENANCE-1

## Summary

The CLI checks publisher membership and pin format, hashes GGUF files, and scans templates and responses.

## Files Changed

- config/model-trust-policy.json
- scripts/security/ouros-model-verify
- scripts/testing/test-ouros-model-verify.py
- config/ci-checks.json
- docs/harness-first/evidence/2026-12-30-weight-provenance-1.md

## Verification

All commands exited 0. Compilation produced no output.

```
python3 -m py_compile scripts/security/ouros-model-verify scripts/testing/test-ouros-model-verify.py
python3 -m unittest scripts/testing/test-ouros-model-verify.py
...
----------------------------------------------------------------------
Ran 3 tests in 2.138s

OK
./scripts/governance/repo-structure-lint.sh --all
[repo-structure] PASS: structure policy checks passed (all).
```

## Risks and Mitigations

Compare the reported digest with an independently authenticated pin. Pattern matching can miss obfuscation and flag benign shell examples. Header checks leave tensor contents unexamined.

## Wiring Contract

CI registers the subprocess tests. Operators invoke audit-source, audit-gguf and scan-output directly. Synthetic inputs exercised all three commands. Runtime enforcement remains pending.

## Rollback

Revert the five listed changes together.

## Follow-ups

Integrate digest comparison into promotion and exercise output scanning with live traffic.
