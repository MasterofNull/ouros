## Objective

Unify Help Center navigation and model onboarding.

## Scope

Three section links, keyboard search and a local checklist. The test inspects the HTML template.

## Verification

```
$ python3 scripts/testing/test-ux-help-onboard-train.py
PASS Help Center navigation, search, onboarding and local assets
$ git diff --check
```

Both exited 0.
