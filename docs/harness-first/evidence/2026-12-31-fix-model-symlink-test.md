## Objective

Align the active.gguf regression test with PR #1185 while retaining the real symlink fixture and catalog checks.

## Workflow/Session IDs

FIX-MODEL-SYMLINK-TEST-1 · codex-20261231-154947-0gbk6h

## Delegation Decision

The owner assigned this test and evidence to a single delegate. The orchestrator handles integration.

## Commands Executed

- `git rev-parse HEAD origin/main`
- `bash -n scripts/testing/test-model-symlink-verification.sh`
- `bash scripts/testing/test-model-symlink-verification.sh` before and after editing

## Validation Evidence

HEAD matched origin/main at bf492a02233cd2378dfad0eb2dca720125b54b59. The original test exited 1 after the deploy helper removal.

```
[test-model-symlink-verification] FAIL: deploy model size helper must dereference symlinks
```

After editing, both Bash commands exited 0.

```
[test-model-symlink-verification] PASS: active.gguf symlink verification dereferences the concrete model target
```

## Rollback Plan

Revert the test and evidence together if the deploy helpers return.

## Residual Risk

The source checks can miss unfamiliar download commands. The publisher declaration check leaves runtime behavior untested.

## Hint Feedback

Check the Models panel redirect and publisher declaration alongside the real stat -L fixture.
