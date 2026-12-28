# Evidence: Hermetic `workspace_fixture` in `test-aq-workspace.py`

## Objective
Make `workspace_fixture` in `scripts/testing/test-aq-workspace.py` independent of both `$HOME/Documents/ouros` and any inherited `OUROS_REPO_ROOT` environment variable by creating `config/zellij/aq-agentic-workspace.kdl` inside the temporary fixture and setting `HOME` and `OUROS_REPO_ROOT` to `str(fixture)`.

## Workflow/Session IDs
- Session: `Simurg@gemini/neon-medium#29ad4a36`
- Implementer: `codex-20261228-130039-hynexg`

## Delegation Decision
- Dispatched bounded test-fixture fix to Codex per Rule 17; independent peer review routed to Sonnet via `ouros-land`.

## Commands Executed
- `HOME=/tmp/hermetic-home OUROS_REPO_ROOT=/tmp/decoy-root python3 scripts/testing/test-aq-workspace.py`
- `python3 scripts/governance/check-python-types.py --staged`

## Validation Evidence
- With `HOME=/tmp/hermetic-home` and `OUROS_REPO_ROOT=/tmp/decoy-root`, all 23 tests in `scripts/testing/test-aq-workspace.py` pass (`Ran 23 tests ... OK`), proving the fixture resolves strictly against its own temporary directory.
- `python3 scripts/governance/check-python-types.py --staged`: PASS (`within baseline`).

## Artifacts
- `scripts/testing/test-aq-workspace.py`

## Rollback Plan
- Revert this commit via `git revert <sha>`.

## Hint Feedback
- Reproduces and eliminates the CI-only `Manifest test groups shard 2` failure on clean runners.
