# INSTALL-DECOUPLE-PRISM-1 R5

## Objective
Keep /var/lib/llama-cpp/models at 0750 root:llama. The dashboard stages imports in /var/lib/nixos-ai-stack/model-imports with an optional writable path for hosts without llama.cpp.

## Workflow/Session IDs
R5 codex-20261230-213917-jefb80

## Delegation Decision
The delegate fixed the import response, registry state and root publisher. Integration review belongs to the orchestrator.

## Commands Executed

- `python3 scripts/testing/test-dashboard-models-prism-import.py`
- `bash scripts/testing/test-quick-deploy-fresh-bootstrap.sh`
- `bash scripts/governance/tier0.d/check-ci-test-coverage.sh`

## Validation Evidence
```
..........
----------------------------------------------------------------------
Ran 10 tests in 0.094s

OK
```

```
PASS: deployment script syntax
[clean-deploy] Script runtime contract validated: 7 required functions present
[clean-deploy] Self-check complete.
PASS: NIX_CONFIG export and five explicit Nix feature flags
PASS: missing-tool bootstrap arguments and bypasses
PASS: fresh host scaffold and preservation on rerun
PASS: flake.nix Home Manager SSOT derivation and 26.11 template hygiene
PASS: host discovery/scaffold runs before preflight
PASS: AI override variables exported to discovery
PASS: arbitrary-user secrets path resolution
```

```
[tier0.d/check-ci-test-coverage] PASS (1055 tests: 967 declared, 88 exempt)
```

Reported prior VM #12 ouros-vm-core completed in 5m26s with 0 failed units and security A+ 100. R5 local checks are recorded above.

## Rollback Plan
Revert the R5 commit and redeploy the previous configuration. Preserve staged files for inspection.

## Residual Risk
The root ai-model-import-publish.path triggers ai-model-import-publish.service. It links the completed copy atomically, removes the staged file and exits nonzero on any failure. A delayed publish can leave the registry available until refreshed.

## Hint Feedback
Check MODEL_DIR before reporting installed and verified. Otherwise report staged and available.


## R6 · 2026-12-31

Listing and both promotion routes reconcile delayed imports. Re-import replaces settled user entries for the same filename. The dashboard distinguishes staged and published files. The publisher rescans staging and quarantines conflicts and invalid files. Tests simulate delayed publication with a filesystem rename. Live service activation and promotion remain unverified.

```console
$ bash -n nixos-quick-deploy.sh

$ python3 -m py_compile ai-stack/mcp-servers/hybrid-coordinator/model_registry.py dashboard/backend/api/routes/models.py scripts/testing/test-dashboard-models-prism-import.py

$ python3 scripts/testing/test-dashboard-models-prism-import.py
............
----------------------------------------------------------------------
Ran 12 tests in 0.152s

OK

$ bash scripts/testing/test-quick-deploy-fresh-bootstrap.sh
PASS: deployment script syntax
[clean-deploy] Script runtime contract validated: 7 required functions present
[clean-deploy] Self-check complete.
PASS: NIX_CONFIG export and five explicit Nix feature flags
PASS: missing-tool bootstrap arguments and bypasses
PASS: fresh host scaffold and preservation on rerun
PASS: flake.nix Home Manager SSOT derivation and 26.11 template hygiene
PASS: host discovery/scaffold runs before preflight
PASS: AI override variables exported to discovery
PASS: arbitrary-user secrets path resolution

$ nix-instantiate --parse nix/modules/roles/ai-stack.nix nix/modules/services/command-center-dashboard.nix nix/modules/services/mcp-servers.nix >/dev/null

$ python3 -m json.tool config/ci-checks.json >/dev/null

$ sed -n '1393,1440p' nix/modules/roles/ai-stack.nix | python3 -c 'import sys,textwrap;compile(textwrap.dedent(sys.stdin.read()),"publisher","exec")'

```
