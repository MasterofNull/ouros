## Objective

Promote skill-audit, alert-to-drop, notify-rsi-watch and qdrant-optimize to ouros commands.

## Workflow/Session IDs

CONSOL-AI-OPS-1 / codex-20270101-033602-e8paso

## Delegation Decision

One delegate owns the four aliases, packaging and regression checks.

## Commands Executed

Run python3 scripts/testing/test-consol-ai-ops.py and the CI coverage, activation manifest and contracts checks.

## Validation Evidence

```text
PASS skill-audit
PASS alert-to-drop
PASS notify-rsi-watch
PASS qdrant-optimize
```

Four help comparisons and legacy imports passed. Coverage accepted 1072 tests. Activation reported 58 entries with zero failures and warnings. Contracts reported zero new boundary violations.

## Rollback Plan

Revert the migration commit and rebuild the CLI suite.

## Residual Risk

The regression test checks Nix declarations as text. Installed links require a package build to verify.

## Hint Feedback

Keep test consumer references on legacy names when those tests load the compatibility scripts.
