# OUROS-MANUALS-DESKTOP-LINKS Evidence

## Objective
Declare the Ouros System & User Manual desktop launcher entry (`xdg.desktopEntries.ouros-help-center`) in Home Manager (`nix/home/base.nix`) and update `nix/modules/services/aq-help-center.nix` branding so the `:8890` Help Center appears in the desktop app launcher and uses canonical Ouros naming.

## Workflow/Session IDs
- Author run: `codex-20261228-211849-f1rupp`
- Orchestrator: `Simurg@gemini/neon-medium#29ad4a36`

## Delegation Decision
Bounded 2-file Nix desktop-entry and branding fix delegated to Codex (`--role implement --mode edit`, Rule 17); independent review via Gemini (`--lanes gemini,sonnet`, Rule 18).

## Commands Executed
- `nix-instantiate --parse nix/home/base.nix >/dev/null`
- `nix-instantiate --parse nix/modules/services/aq-help-center.nix >/dev/null`

## Validation Evidence
- Both parse commands above exited 0 with empty stderr and stdout redirected to `/dev/null`.
- The manual launcher reads `mySystem.services.helpCenter.port` from `systemConfig` with fallback 8890.
- `desktop-file-validate` exited 1 for `Categories=Documentation;Help;System;` with this output.

```text
/tmp/tmp62ewza50.desktop: error: value "Documentation;Help;System;" for key "Categories" in group "Desktop Entry" contains an unregistered value "Help"; values extending the format should start with "X-"
```

The generated entry with `Categories=Documentation;System;` exited 0 with empty stdout and stderr.

## Rollback Plan
Revert `nix/home/base.nix` and `nix/modules/services/aq-help-center.nix` and remove this evidence file.

## Residual Risk
Low: declarative desktop entry addition only; live menu appearance activates on the next `nixos-rebuild switch`.

## Hint Feedback
Followed existing `xdg.desktopEntries` pattern in `nix/home/base.nix`.
