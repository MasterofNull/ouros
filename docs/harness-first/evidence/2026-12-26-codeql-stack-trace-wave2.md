## Objective
Sanitize nine Wave 2 exception responses while retaining server logs.
## Workflow/Session IDs
codex-20261226-200739-em0dem
## Delegation Decision
Bounded Codex delegate.
## Commands Executed
```sh
python3 -m py_compile ai-stack/mcp-servers/aidb/vscode_telemetry.py ai-stack/mcp-servers/container-engine/server.py ai-stack/mcp-servers/embeddings-service/server.py templates/mcp-servers/embeddings-service/server.py ai-stack/mcp-servers/hybrid-coordinator/extensions/identity_handlers.py dashboard/backend/api/routes/health.py dashboard/backend/api/routes/deployments.py
bash scripts/testing/check-harness-first-pr-evidence-gate.sh
```
## Validation Evidence
Compilation exited 0 with empty output.
```
PASS: no changed files in diff; skipping
PASS: harness-first PR evidence gate satisfied (1 evidence file(s))
```
## Rollback Plan
Revert the eight staged paths together.
## Residual Risk
Runtime behavior and CodeQL closure require integration checks.
## Hint Feedback
Both deployment search paths expose semantic sync failures.
