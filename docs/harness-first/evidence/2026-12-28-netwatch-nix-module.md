# NETWATCH-2 Evidence (`nix/modules/security/netwatch.nix`)

## Objective
Add opt-in declarative NixOS module `nix/modules/security/netwatch.nix` wiring audit-only Cilium Tetragon egress and `/proc` TracingPolicy, optional `OpenSnitch` eBPF mode, and optional `/proc` `hidepid=2` hardening.

## Workflow/Session IDs
- Author run: `codex-20261228-233138-s9igkz`
- Orchestrator: `Simurg@gemini/neon-medium#29ad4a36`

## Delegation Decision
Bounded opt-in NixOS security module delegated to Codex (`--role implement --mode edit`, Rule 17); independent review via Gemini (`--lanes gemini,sonnet`, Rule 18).

## Commands Executed
- `nix-instantiate --parse nix/modules/security/netwatch.nix >/dev/null`
- `nix-instantiate --parse nix/modules/security/default.nix >/dev/null`
- `python3 scripts/testing/test-netwatch-nix-module.py`
- `bash scripts/governance/tier0.d/check-ci-test-coverage.sh`

## Validation Evidence
- Both Nix parses exited 0.
- `python3 scripts/testing/test-netwatch-nix-module.py` — `Netwatch checks passed` (verifies opt-in defaults, audit-only TracingPolicy with zero `Sigkill`, `ebpf` OpenSnitch monitor, and `default.nix` import).
- NixOS evaluation with stub Tetragon option verified `OpenSnitch` selected `ebpf` and `/proc` retained `nosuid,noexec,nodev` alongside `hidepid=2,gid=39020`.
- `bash scripts/governance/tier0.d/check-ci-test-coverage.sh` — PASS.

## Rollback Plan
Remove `./netwatch.nix` from `nix/modules/security/default.nix`, archive `nix/modules/security/netwatch.nix` and `scripts/testing/test-netwatch-nix-module.py`, and remove its entry from `config/ci-checks.json`.

## Residual Risk
Low: `mySystem.security.netwatch.enable` defaults to `false` (strictly opt-in); all Tetragon probes are audit-only (zero process termination).

## Hint Feedback
Matched `nix/modules/security/tetragon-ebpf.nix` option conventions and preserved `/proc` default mount flags.
