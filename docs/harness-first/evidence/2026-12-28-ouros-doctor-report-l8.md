## Objective
L8 local Markdown and JSON diagnostics.

## Workflow/Session IDs
codex-20261228-161552-58jut1

## Delegation Decision
Headless implementation with orchestrator review.

## Commands Executed
## Validation Evidence
```
$ bash -n scripts/system/ouros-doctor
$ scripts/system/ouros-doctor --report-json | head -n 20
{
  "os": "Ouros 26.11 (Zokor)",
  "kernel": "7.4.0",
  "cpu": "model name : AMD Ryzen 7 PRO 5850U with Radeon Graphics",
  "ram": "MemTotal: 28546280 kB",
  "gpu": "07:00.0 VGA compatible controller [0300]: Advanced Micro Devices, Inc. [AMD/ATI] Cezanne [Radeon Vega Series / Radeon Vega Mobile Series] [1002:1638] (rev d1)",
  "nixos_generation": "system-1047-link",
  "failed_units": "none reported",
  "ai_stack": {
    "llama-cpp": "active",
    "llama-cpp-embed": "active",
    "ai-hybrid-coordinator": "active",
    "ai-aidb": "active",
    "ai-switchboard": "active"
  }
}
$ python3 -m py_compile scripts/testing/test-ouros-doctor-report.py
$ python3 scripts/testing/test-ouros-doctor-report.py
PASS ouros-doctor local reports
$ scripts/governance/check-python-types.py --staged
PASS: python type/lint gate, 1 files, {'basedpyright': 0, 'ruff': 0} within baseline
```

## Artifacts
scripts/system/ouros-doctor, scripts/testing/test-ouros-doctor-report.py and config/ci-checks.json.

## Residual Risk
PATH isolation checks external commands only. Service states indicate systemd activity. Redaction covers tested patterns.

## Rollback Plan
Revert the integrated L8 change as a unit.

## Hint Feedback
Resolve Bash from PATH on NixOS.
