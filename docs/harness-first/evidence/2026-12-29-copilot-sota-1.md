## Objective
Scope Copilot roles and provide opt-in Nix packages.

## Workflow/Session IDs
COPILOT-SOTA-1 / codex-20261229-205225-vwc4bl

## Delegation Decision
Bounded implementation with independent review pending.

## Commands Executed
```sh
ruff check scripts/testing/test-copilot-sota-config.py
basedpyright scripts/testing/test-copilot-sota-config.py
python3 scripts/testing/test-copilot-sota-config.py
bash scripts/governance/check-script-header-standards.sh
nix-instantiate --parse nix/modules/services/copilot-cli.nix >/dev/null && nix-instantiate --parse nix/modules/services/default.nix >/dev/null && echo NIX_PARSE_OK
nix fmt -- --fail-on-change nix/modules/services/copilot-cli.nix nix/modules/services/default.nix
bash scripts/governance/tier0.d/check-sterility-leak-guard.sh --pre-commit
git status --short
```

## Validation Evidence
Outputs in command order. The formatter warning path is redacted.

```text
All checks passed!
exit 0
0 errors, 0 warnings, 0 notes
exit 0
Copilot configuration checks passed
exit 0
[script-header] PASS: header standards validated (2 files checked).
exit 0
NIX_PARSE_OK
exit 0
warning: Git tree '[redacted]' is dirty
traversed 2 files
emitted 2 files for processing
formatted 0 files (0 changed) in 6ms
exit 0
[tier0.d/check-sterility-leak-guard] PASS
exit 0
A  .github/agents/ouros-cve-remediator.agent.md
A  .github/agents/ouros-hygiene-sweeper.agent.md
A  .github/agents/ouros-reviewer.agent.md
A  .github/instructions/formal.instructions.md
A  .github/instructions/governance.instructions.md
A  .github/instructions/nix.instructions.md
A  .github/instructions/python.instructions.md
A  .github/instructions/rust.instructions.md
A  .github/workflows/copilot-setup-steps.yml
M  config/ci-checks.json
A  nix/modules/services/copilot-cli.nix
M  nix/modules/services/default.nix
A  scripts/testing/test-copilot-sota-config.py
A  docs/harness-first/evidence/2026-12-29-copilot-sota-1.md
exit 0
```

## Rollback Plan
Revert the slice or disable mySystem.ai.copilot.enable for local packages.

## Residual Risk
Cloud execution and host activation remain untested. Role instructions depend on client enforcement.

## Hint Feedback
Use the header checker directly under scripts/governance.
