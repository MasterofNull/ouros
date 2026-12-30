## Objective

Require sandboxed builds without fallback, signed substitutions and full workflow SHA pins.

## Workflow/Session IDs

SUPPLY-CHAIN-1 / codex-20261230-030435-f147z1

## Delegation Decision

Bounded implementation with integration review assigned to the orchestrator.

## Commands Executed

```sh
python3 scripts/testing/test-supply-chain-hardening.py
python3 -m py_compile scripts/testing/test-supply-chain-hardening.py
python3 scripts/governance/check-python-types.py --staged
bash scripts/governance/check-script-header-standards.sh --changed --base origin/main --head "$(git write-tree)"
python3 - <<'PY'
import runpy, subprocess
from pathlib import Path
from unittest.mock import patch
suite = runpy.run_path("scripts/testing/test-supply-chain-hardening.py")["SupplyChain"]
baseline = subprocess.check_output(["git","show","origin/main:nix/modules/core/base.nix"], text=True)
for method, source in [("test_nix_supply_chain_settings", baseline),
                       ("test_github_actions_sha_pinned", "uses: actions/checkout@v4")]:
    with patch.object(Path,"read_text",return_value=source), patch.object(Path,"glob",return_value=[Path("probe.yaml")]):
        try:
            getattr(suite(),method)()
        except AssertionError as error:
            print(method, str(error)[:90])
        else:
            raise SystemExit("Unexpected pass")
PY
```

## Validation Evidence

The origin/main module failed the sandbox assertion for `sandbox = lib.mkForce true;`.
The synthetic workflow failed the 40-character SHA assertion for `v4` at probe.yaml:1.

```text
Ran 2 tests in 0.006s

OK
PASS: python type/lint gate, 1 files, {'basedpyright': 0, 'ruff': 0} within baseline
[script-header] PASS: header standards validated (1 files checked).
```

## Rollback Plan

Revert all four files together and reevaluate the host configuration.

- nix/modules/core/base.nix
- scripts/testing/test-supply-chain-hardening.py
- config/ci-checks.json
- docs/harness-first/evidence/2026-12-30-supply-chain-1.md

## Residual Risk

The offline scan covers line-based workflow syntax. Runtime enforcement remains unverified.

## Hint Feedback

All three settings use lib.mkForce. The Phase 11.2.2 signature comment is restored.
