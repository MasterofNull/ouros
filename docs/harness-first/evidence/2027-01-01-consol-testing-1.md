# Evidence: CONSOL-TESTING-1 (Promote `ouros-live-oracle` and `ouros-dr-drill`)

## Objective
Promote the live oracle (`ouros-live-oracle`) and disaster recovery drill (`ouros-dr-drill`) to canonical `ouros-*` commands, keeping `aq-*` compatibility shims and Nix CLI package aliases.

## Workflow/Session IDs
- Delegate branch: `delegate/codex-20270101-041653-9clrpd`
- PR: `#1230`

## Delegation Decision
- Implementer: Codex (`codex-20270101-041653-9clrpd`)
- Scope: Two testing commands (`scripts/testing/ouros-live-oracle`, `scripts/testing/ouros-dr-drill`), compatibility shims, Nix CLI package aliases (`nix/modules/core/ouros-cli.nix`), activation manifest, and CI coverage (`scripts/testing/test-consol-testing.py`).

## Commands Executed
- `python3 scripts/testing/test-consol-testing.py`
- `./scripts/governance/ouros-preflight --json`

## Validation Evidence
- The compatibility test imported both legacy shims and promoted `ouros-*` modules and verified their callable entry points and Nix CLI package aliases (`ouros-live-oracle`, `ouros-dr-drill`, `ouros-oracle`, `aq-live-oracle`, `aq-dr-drill`).

## Rollback Plan
- Revert the promotion commit and rebuild the CLI package.

## Residual Risk
- The import check validates static module wiring and CLI packaging; live host probes and package activation are verified on the next batched NixOS host rebuild/switch.

## Hint Feedback
- Canonical `ouros-preflight` evidence heading contract applied cleanly.
