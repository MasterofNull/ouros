# UI Wave 1 card wiring

The Coordinator Status card uses the reported status. Compliance loads on startup and refresh. `#manualLink` uses the current host and the default Help Center port (`data-help-port="8890"`).

## Card test against origin/main 5f97541f2

```sh
python3 - <<'PY'
import subprocess
from pathlib import Path

test = Path("scripts/testing/test-ui-wave1-card-wiring.py")
source = test.read_text()
for name in ("dashboard.html", "assets/dashboard.js"):
    source = source.replace(
        f'(root / "{name}").read_text()',
        f'subprocess.check_output(["git", "show", "origin/main:{name}"], text=True)',
    )
exec(compile(source, str(test), "exec"), {"__file__": str(test), "subprocess": subprocess})
PY
```

```text
Traceback (most recent call last):
  File "<stdin>", line 11, in <module>
  File "scripts/testing/test-ui-wave1-card-wiring.py", line 11, in <module>
    assert obsolete.lower() not in html.lower(), obsolete
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: no backend route reports this yet
```

## python3 scripts/testing/test-aq-decide-s8.py

```text
Running DEC-S8 validation suite...
PASS: compute_psi verified (psi=1.6636)
PASS: check_calibration_drift verified (gap=0.25, drifted=True)
PASS: agent-auth 'decide' policy restriction verified
PASS: dashboard DEC-S8 integration verified
ALL DEC-S8 TESTS PASSED (4/4)
```

## python3 scripts/testing/run-test-group.py tests-dashboard

```text
scripts/testing/test-ui-wave1-card-wiring.py timeout=120s wall=0.1s
scripts/testing/test-dashboard-approval-inbox.py timeout=120s wall=0.7s
scripts/testing/test-dashboard-cockpit-steering.py timeout=120s wall=1.1s
scripts/testing/test-dashboard-command-center-graphs.py timeout=120s wall=0.0s
scripts/testing/test-dashboard-command-center-graph-payloads.py timeout=120s wall=0.8s
scripts/testing/test-dashboard-ai-metrics-switchboard-local-runtime.py timeout=120s wall=2.8s
scripts/testing/test-dashboard-compat-routes.py timeout=120s wall=2.0s
scripts/testing/test-dashboard-agent-replay.py timeout=120s wall=4.3s
scripts/testing/test-dashboard-context-store-ui.py timeout=120s wall=2.9s
scripts/testing/test-dashboard-insights-report-cache.py timeout=120s wall=0.2s
scripts/testing/test-dashboard-layered-health-precedence.py timeout=120s wall=0.8s
scripts/testing/test-dashboard-deployment-execution.py timeout=120s wall=2.5s
scripts/testing/test-dashboard-no-false-values.py timeout=120s wall=1.2s
scripts/testing/test-dashboard-onclick-exports.py timeout=120s wall=0.3s
scripts/testing/test-dashboard-governance-projection.py timeout=120s wall=3.7s
scripts/testing/test-dashboard-qa-runner-runtime-env.py timeout=120s wall=0.2s
scripts/testing/test-dashboard-loop-status-fallback.py timeout=120s wall=1.8s
scripts/testing/test-dashboard-qa-singleflight.py timeout=120s wall=0.1s
scripts/testing/test-dashboard-graph-visualization.py timeout=120s wall=3.0s
scripts/testing/test-dashboard-safe-osi-layered.py timeout=120s wall=0.3s
scripts/testing/test-dashboard-runtime-controls.py timeout=120s wall=2.5s
scripts/testing/test-dashboard-orchestration-events.py timeout=120s wall=2.9s
scripts/testing/test-dashboard-search-filter-logic.py timeout=120s wall=2.7s
scripts/testing/test-dashboard-sota-cards.py timeout=120s wall=0.5s
scripts/testing/test-dashboard-security-scan-automation.py timeout=120s wall=2.9s
scripts/testing/test-dashboard-testing-execution.py timeout=120s wall=2.5s
scripts/testing/test-dashboard-workflow-graphs.py timeout=120s wall=2.6s
run-test-group tests-dashboard: 27/27 passed
```
