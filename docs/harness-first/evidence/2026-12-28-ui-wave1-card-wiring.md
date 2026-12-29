# UI Wave 1 card wiring

The Coordinator Status card uses the reported status. Compliance loads on startup and refresh. The manual uses the current host and configured help port.

## Card test against origin/main df955d3

The test read both dashboard assets from Git in memory.

```text
Traceback (most recent call last):
  File "<stdin>", line 12, in <module>
  File "scripts/testing/test-ui-wave1-card-wiring.py", line 11, in <module>
    assert obsolete.lower() not in html.lower(), obsolete
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: no backend route reports this yet
```

## python3 scripts/testing/run-test-group.py tests-dashboard

```text
scripts/testing/test-ui-wave1-card-wiring.py timeout=120s wall=0.1s
scripts/testing/test-dashboard-approval-inbox.py timeout=120s wall=0.7s
scripts/testing/test-dashboard-cockpit-steering.py timeout=120s wall=1.0s
scripts/testing/test-dashboard-command-center-graphs.py timeout=120s wall=0.0s
scripts/testing/test-dashboard-command-center-graph-payloads.py timeout=120s wall=0.9s
scripts/testing/test-dashboard-ai-metrics-switchboard-local-runtime.py timeout=120s wall=2.7s
scripts/testing/test-dashboard-compat-routes.py timeout=120s wall=2.3s
scripts/testing/test-dashboard-context-store-ui.py timeout=120s wall=3.2s
scripts/testing/test-dashboard-agent-replay.py timeout=120s wall=4.9s
scripts/testing/test-dashboard-insights-report-cache.py timeout=120s wall=0.3s
scripts/testing/test-dashboard-deployment-execution.py timeout=120s wall=3.0s
scripts/testing/test-dashboard-layered-health-precedence.py timeout=120s wall=1.3s
scripts/testing/test-dashboard-loop-status-fallback.py timeout=120s wall=2.1s
scripts/testing/test-dashboard-no-false-values.py timeout=120s wall=1.5s
scripts/testing/test-dashboard-onclick-exports.py timeout=120s wall=0.3s
scripts/testing/test-dashboard-qa-runner-runtime-env.py timeout=120s wall=0.1s
scripts/testing/test-dashboard-qa-singleflight.py timeout=120s wall=0.1s
scripts/testing/test-dashboard-governance-projection.py timeout=120s wall=5.2s
scripts/testing/test-dashboard-graph-visualization.py timeout=120s wall=4.1s
scripts/testing/test-dashboard-safe-osi-layered.py timeout=120s wall=0.3s
scripts/testing/test-dashboard-orchestration-events.py timeout=120s wall=2.7s
scripts/testing/test-dashboard-runtime-controls.py timeout=120s wall=2.7s
scripts/testing/test-dashboard-sota-cards.py timeout=120s wall=0.5s
scripts/testing/test-dashboard-search-filter-logic.py timeout=120s wall=2.8s
scripts/testing/test-dashboard-security-scan-automation.py timeout=120s wall=3.1s
scripts/testing/test-dashboard-testing-execution.py timeout=120s wall=2.5s
scripts/testing/test-dashboard-workflow-graphs.py timeout=120s wall=2.5s
run-test-group tests-dashboard: 27/27 passed

```
