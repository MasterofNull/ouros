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
- Both Nix parses exited 0.
- `xdg.desktopEntries.ouros-help-center` declares `Ouros System & User Manual` launching `xdg-open http://127.0.0.1:8890`.

## Rollback Plan
Revert `nix/home/base.nix` and `nix/modules/services/aq-help-center.nix` and remove this evidence file.

## Residual Risk
Low: declarative desktop entry addition only; live menu appearance activates on the next `nixos-rebuild switch`.

## Hint Feedback
Followed existing `xdg.desktopEntries` pattern in `nix/home/base.nix`.
