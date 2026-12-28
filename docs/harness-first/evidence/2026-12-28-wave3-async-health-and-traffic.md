# Wave 3 async health and traffic

## Objective
Replace blocking TCP probes and sequential HTTP probes in `ops_handlers.py` with async/concurrent probes, and switch `_collect_subsystem_traffic` in `aistack.py` to delta-based CPU/NATS classification.

## Verification
The isolated tests cover TCP cleanup, overlapping HTTP probes with one failure, and fractional CPU growth after 90 lifetime seconds. Samples older than 60 seconds establish a fresh baseline.

```text
$ python3 scripts/testing/test-wave3-async-health-and-traffic.py
..
----------------------------------------------------------------------
Ran 2 tests in 0.173s

OK
```

```text
$ python3 scripts/governance/check-python-types.py --staged
PASS: python type/lint gate, 3 files, {'basedpyright': 90, 'ruff': 744} within baseline
```

## Workflow/Session IDs
- Session: `Simurg@gemini/neon-medium#29ad4a36`
- Implementer: `codex-20261228-114416-qynxra`

## Checks
- `python3 scripts/testing/test-wave3-async-health-and-traffic.py`: 2/2 OK
- `python3 scripts/governance/check-python-types.py --staged`: PASS (`within baseline`)

## Residual Risk
- Live `/health/detailed` and `/health/aggregate` latency under production load will be verified on the next host switch + `ouros-live-flush --json`.

## Delegation Decision
- Dispatched bounded implementation slice to Codex (`codex-20261228-114416-qynxra`) per Rule 17; independent peer review routed to Sonnet via `ouros-land`.

## Artifacts
- `ai-stack/mcp-servers/hybrid-coordinator/workflow/ops_handlers.py`
- `dashboard/backend/api/routes/aistack.py`
- `scripts/testing/test-wave3-async-health-and-traffic.py`
- `config/ci-checks.json`

## Commands Executed
- `python3 scripts/testing/test-wave3-async-health-and-traffic.py` -> 2/2 OK
- `python3 scripts/governance/check-python-types.py --staged` -> PASS (`within baseline`)

## Next Actions
- Land via `ouros-land --auto-merge` and validate live after next host switch.

## Validation Evidence
- Isolated tests passed (2/2 OK) and staged Python type/lint gate passed within baseline (`basedpyright: 90, ruff: 744`).

## Rollback Plan
- Revert this single squash commit via `git revert <sha>` to restore previous synchronous health probes and lifetime-CPU traffic classification.

## Hint Feedback
- Applied Wave 3 multi-model systems review findings directly; no hint friction encountered.

CPU traffic review

```text
$ python3 scripts/testing/test-wave3-async-health-and-traffic.py
..
----------------------------------------------------------------------
Ran 2 tests in 0.254s

OK
$ python3 scripts/governance/check-python-types.py --staged
PASS: python type/lint gate, 2 files, {'basedpyright': 46, 'ruff': 652} within baseline
```
