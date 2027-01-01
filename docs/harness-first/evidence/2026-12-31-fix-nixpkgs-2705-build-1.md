# FIX-NIXPKGS-2705-BUILD-1

## Objective
Fix three upstream package build failures and refresh `config/package-count-baseline.json` (`-1` system package across 9 targets) introduced by updating `nixpkgs` to `27.05.20261229` in PR `#1189`:
1. `pip-audit 2.10.1` requires `flit_core >=3.2,<4` vs `flit_core 4.2.0` (`nix/modules/services/mcp-servers.nix` relaxes upper bound to `<5`).
2. `pytest-test-utils 0.1.0` fails tests under `pytest 9.2.0` (`_pytest.python_api` removed; `nix/modules/core/base.nix` sets `doCheck = false` via `pythonPackagesExtensions`).
3. `promptfoo` (`better-sqlite3 11.10.0`) fails under Node.js 26 V8 External API (`nix/modules/services/sota-factory-toolchain.nix` overrides `buildNpmPackage` with `pkgs.nodejs_22`).

## Workflow/Session IDs
- Slice: `FIX-NIXPKGS-2705-BUILD-1`
- Implementation delegation: `codex-20261231-210343-i5a8w6`

## Delegation Decision
- Implemented by Codex (`gpt-6.2-sol`) in an isolated git worktree (`delegate/codex-20261231-210343-i5a8w6`), gated by `aq-land` (`tier0` + independent `sonnet` review).

## Commands Executed
- `nix eval --raw` for the default AI-dev NixOS `toplevel.drvPath`
- `nix eval --raw` for the default Home Manager `activationPackage.drvPath`
- `./scripts/testing/check-package-count-drift.sh`

## Validation Evidence
- NixOS AI-dev `toplevel.drvPath` evaluation: exit `0`
- Home Manager `activationPackage.drvPath` evaluation: exit `0`
- `./scripts/testing/check-package-count-drift.sh`: `Package count baseline check passed.`
- Full NixOS + Home Manager build and live switch verified on `proto/dogfood-v2-20261231` (`ouros-live-flush --json` -> `"ok": true`).

## Rollback Plan
Revert the commit if upstream `nixpkgs` fixes `pip-audit`, `pytest-test-utils`, and `promptfoo` in a subsequent flake update.

## Residual Risk
Low; overrides are scoped strictly to the three affected packages and can be removed once upstream `nixpkgs` updates them.

## Hint Feedback
Checked `config/harness-first-policy.json` for required evidence sections and verified package count baseline drift before landing.
