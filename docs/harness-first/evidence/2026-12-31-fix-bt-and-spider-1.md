## Objective

Stabilize dual BLE HID, restore spider CLI and lock access, and suppress two greeter reload warnings.

## Workflow/Session IDs

FIX-BT-AND-SPIDER-1 / codex-20270101-000351-v0ci8s

## Delegation Decision

Headless implementation with integration reserved for the orchestrator.

## Commands Executed

```sh
env XDG_CACHE_HOME=/tmp/codex-bt-cache python3 scripts/testing/test-bluetooth-and-hud-resolved.py
nix-instantiate --parse nix/modules/services/mcp-servers.nix >/dev/null
python3 -m py_compile scripts/system/ouros-quickshell-telemetry scripts/testing/test-bluetooth-and-hud-resolved.py
bash scripts/governance/repo-structure-lint.sh && bash scripts/governance/check-script-header-standards.sh
```

## Validation Evidence

Before the fix, live logs showed `[Errno 30] Read-only file system: .../.agent/collaboration/rsi-incidents.lock`, `[Errno 2] No such file or directory: gh` and `ACL packet for unknown connection handle 16` with `disable_clkreq=N`.

The spider lacked RSI_STATE_DIR and writable access to aiStackRsiDir. This caused rsi_paths.runtime_dir to fall back to read-only .agent/collaboration. The service now sets RSI_STATE_DIR and grants write access to aiStackRsiDir. Six tests passed covering the spider configuration, Bluetooth settings and HUD filtering. Nix parsing, Python compilation and both governance checks passed.

 Nix parsing, compilation and structure lint passed. Header check reported no target scripts.

## Rollback Plan

Revert the slice patch and reactivate the prior configuration.

## Residual Risk

BlueZ LE intervals and disable_clkreq hardware stability remain unverified until deployed and measured live on hardware. Spider lock access and greeter filtering await live checks.

## Hint Feedback

The resolved configuration test checks effective BlueZ values and PCI options together.
