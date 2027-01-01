## Objective
Promote four workflow commands while preserving existing callers.

## Workflow/Session IDs
CONSOL-AI-WORKFLOW-1

## Delegation Decision
One bounded implementation slice with separate integration review.

## Commands Executed
The regression test invokes both names with --help.

## Validation Evidence
Run python3 scripts/testing/test-consol-ai-workflow.py to verify help parity and install directives.

## Rollback Plan
Revert the promotion as one change.

## Residual Risk
The test checks source wiring. Package deployment requires separate verification.

## Hint Feedback
Check consumer references against the spelling used by each caller.
