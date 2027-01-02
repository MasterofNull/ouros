# A2A-1 Agent Card

## Objective
Expose agent discovery at the root and under the dashboard API.

## Workflow/Session IDs
A2A-1

## Delegation Decision
Bounded dashboard implementation and unit validation.

## Commands Executed
```sh
python3 -m unittest scripts/testing/test-dashboard-a2a-route.py
python3 scripts/governance/check-python-types.py --staged
bash scripts/governance/check-script-header-standards.sh --changed --base HEAD --head "$(git write-tree)"
bash scripts/governance/tier0.d/check-active-wiring.sh
bash scripts/governance/tier0.d/check-sterility-leak-guard.sh --pre-commit
git diff --cached --check
python3 -m py_compile dashboard/backend/api/routes/a2a.py dashboard/backend/api/main.py scripts/testing/test-dashboard-a2a-route.py
```

## Validation Evidence
```text
.
----------------------------------------------------------------------
Ran 1 test in 0.043s

OK
PASS: python type/lint gate, 3 files, {'basedpyright': 1, 'ruff': 14} within baseline
[script-header] PASS: header standards validated (1 files checked).
PASS [active-wiring]: 0 target(s) checked, all wired into active callers.
[tier0.d/check-sterility-leak-guard] PASS
```
The diff and compilation checks exited zero with empty output.

## Rollback Plan
Revert the five files together.

## Residual Risk
Availability reflects operator configuration. Set OUROS_CODEX_AVAILABLE, OUROS_GEMINI_AVAILABLE, OUROS_CLAUDE_AVAILABLE or OUROS_LOCAL_QWEN_AVAILABLE to 1 or 0. Other values yield unknown.

## Hint Feedback
Register the router at the application root to preserve both paths.
