# FIX-SPIDER-PROCPS-1

## Objective

Provide pgrep through the ai-health-spider service PATH.

## Workflow/Session IDs

FIX-SPIDER-PROCPS-1

## Delegation Decision

The regression checks the service package list directly.

## Commands Executed

`python3 scripts/testing/test-health-spider-loop-regression.py`

## Rollback Plan

Revert the procps addition to restore the prior service PATH.

## Residual Risk

The regression checks the declaration. Runtime availability depends on activation.

## Hint Feedback

Check the service PATH when a command works in an interactive shell.

## Validation Evidence

## Before

```
.....F.                                                                  [100%]
=================================== FAILURES ===================================
___________________ test_spider_service_path_includes_procps ___________________

    def test_spider_service_path_includes_procps():
        module = Path(__file__).resolve().parents[2] / "nix/modules/services/mcp-servers.nix"
        service = module.read_text().split("systemd.services.ai-health-spider = {", 1)[1]
        path = service.split("serviceConfig =", 1)[0].split("path =", 1)[1].split("[", 1)[1]
        packages = path.split("]", 1)[0].split()
>       assert "procps" in packages or "pkgs.procps" in packages, "ai-health-spider.path must provide pgrep via procps"
E       AssertionError: ai-health-spider.path must provide pgrep via procps
E       assert ('procps' in ['bash', 'coreutils', 'curl', 'gnugrep', 'python3'] or 'pkgs.procps' in ['bash', 'coreutils', 'curl', 'gnugrep', 'python3'])

scripts/testing/test-health-spider-loop-regression.py:101: AssertionError
=============================== warnings summary ===============================
<frozen importlib._bootstrap>:538
  <frozen importlib._bootstrap>:538: DeprecationWarning: the load_module() method is deprecated and slated for removal in Python 3.15; use exec_module() instead

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
=========================== short test summary info ============================
FAILED scripts/testing/test-health-spider-loop-regression.py::test_spider_service_path_includes_procps
1 failed, 6 passed, 1 warning in 0.31s
```

## After adding procps

```
.......                                                                  [100%]
=============================== warnings summary ===============================
<frozen importlib._bootstrap>:538
  <frozen importlib._bootstrap>:538: DeprecationWarning: the load_module() method is deprecated and slated for removal in Python 3.15; use exec_module() instead

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
7 passed, 1 warning in 0.47s
```
