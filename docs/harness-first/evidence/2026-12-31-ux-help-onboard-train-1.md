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

Both exited 0. The follow-up test rendered the page with custom ports, checked the dashboard panel ID and unit environment, and inspected the search failure branch. The previous template would fail the label and panel checks because panel-model-manager is absent. The previous unit omitted both variables and the error handler replaced the results instead of appending a status.
