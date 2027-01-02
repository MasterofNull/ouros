# FIX-PRSI-PATH-LIMIT-1: Declarative Start/Trigger Limit Fix for ai-prsi-rsi-dispatch

## Objective
Prevent `ai-prsi-rsi-dispatch.path` from faulting permanently with `Result: unit-start-limit-hit` during burst incident writes to `rsi-incidents.new`.

## Workflow/Session IDs
FIX-PRSI-PATH-LIMIT-1

## Delegation Decision
Bounded Nix module + regression test slice implemented by Codex in an isolated worktree; orchestrator validates and lands via `ouros-land`.

## Commands Executed
```sh
python3 scripts/testing/test-prsi-dispatch-path-unit.py
ruff check scripts/testing/test-prsi-dispatch-path-unit.py
python3 -m py_compile scripts/testing/test-prsi-dispatch-path-unit.py
nix-instantiate --parse nix/modules/roles/ai-stack.nix >/dev/null
nix fmt -- --fail-on-change nix/modules/roles/ai-stack.nix
```

## Validation Evidence
- Fails-without-the-fix: both assertions in `scripts/testing/test-prsi-dispatch-path-unit.py` failed against pre-fix `nix/modules/roles/ai-stack.nix` (`FAILED (failures=2)`).
- After fix: `Ran 1 test in 0.005s — OK`, `ruff check`: `All checks passed!`, `nix fmt -- --fail-on-change`: `formatted 1 files (0 changed)`, `nix-instantiate --parse`: exit 0.

## Rollback Plan
Revert the `unitConfig` and `TriggerLimitIntervalSec` additions in `nix/modules/roles/ai-stack.nix` and remove `scripts/testing/test-prsi-dispatch-path-unit.py` from `config/ci-checks.json`.

## Residual Risk
Declarative Nix changes take effect on the next `nixos-rebuild switch`; live host clearing requires `sudo systemctl reset-failed ai-prsi-rsi-dispatch.path && sudo systemctl start ai-prsi-rsi-dispatch.path`.

## Hint Feedback
`ai-prsi-rsi-dispatch.service` is already serialized by its Python queue lock and `--limit=1`, so removing systemd's 5-per-10s start burst limit prevents false permanent `.path` unit failure during multi-probe incident bursts.
