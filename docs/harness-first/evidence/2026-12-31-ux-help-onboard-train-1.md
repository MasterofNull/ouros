## Objective

Unify Help Center navigation and model onboarding.

## Workflow/Session IDs

UX-HELP-ONBOARD-TRAIN-1

- Initial implementation `codex-20261231-191824-0au9x1`
- Evidence follow-up `codex-20270101-065226-0pybb5`

## Delegation Decision

The orchestrator delegated the evidence correction and preflight checks to Codex.

## Scope

Three section links, keyboard search and a local checklist. The test inspects the HTML template.

## Commands Executed

The evidence follow-up ran the template and static checks with Bash and the Help Center test with Python 3.

- `scripts/testing/check-harness-first-evidence-template.sh`
- `scripts/testing/check-harness-first-static-gates.sh`
- `scripts/testing/test-ux-help-onboard-train.py`

## Validation Evidence

```
$ python3 scripts/testing/test-ux-help-onboard-train.py
PASS Help Center navigation, search, onboarding and local assets
$ git diff --check
```

## Rollback Plan

Revert the evidence correction independently. To roll back the Help Center changes, revert the routing fix before the initial implementation.

## Residual Risk

The template checks leave keyboard focus and search behavior in a live browser unverified.

## Hint Feedback

The preflight identified the missing session heading. Checking the full policy list revealed six more missing headings.

Both exited 0. The follow-up test rendered the page with custom ports, checked the dashboard panel ID and unit environment, and inspected the search failure branch. The previous template would fail the label and panel checks because panel-model-manager is absent. The previous unit omitted both variables and the error handler replaced the results instead of appending a status.
