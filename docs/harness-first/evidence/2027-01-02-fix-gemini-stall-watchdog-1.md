## Objective

Bound silent blocking Gemini calls and flag dead fleet workers for issue #1263.

## Workflow/Session IDs

FIX-GEMINI-HEADLESS-STALL-WATCHDOG-1, codex-20270101-231632-iqo1o3

## Delegation Decision

The assigned worker used the existing process group helpers and a local sleeping stub.

## Commands Executed

- `bash -n scripts/ai/delegate-to-gemini`
- `python3 -m py_compile scripts/ai/aq-fleet-monitor scripts/testing/test-gemini-stall-watchdog.py`
- `python3 scripts/testing/test-gemini-stall-watchdog.py`
- `python3 scripts/governance/ouros-preflight --json`

## Validation Evidence

With source reads redirected to HEAD, the timeout setting assertion failed and the missing PID helper caused an error. Both tests passed after editing in 2.244 seconds total. The silent group returned 124 with a two-second deadline. Syntax checks passed and preflight returned `"ok": true`.

## Rollback Plan

Revert the slice commit. Set GEMINI_FIRST_BYTE_TIMEOUT_SECS to 0 to disable the watchdog alone.

## Residual Risk

Any output byte ends monitoring. A reused PID may appear active. Tests exercised extracted code with local processes.

## Hint Feedback

Use runpy for the hyphenated test filename. A dotted import failed.
