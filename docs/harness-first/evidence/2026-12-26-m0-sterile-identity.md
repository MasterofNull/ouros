# Slice M0: Sterile Identity & Zero-Hardcoded-User Ratchet

## Objective

Eliminate hardcoded personal usernames (`hyperd`) in `nix/modules/services/oncalld.nix` and `scripts/deploy/ouros-host-init`, and enforce a permanent fail-closed Tier-0 ratchet (`scripts/governance/tier0.d/check-no-hardcoded-identity.sh`) so personal deployment identities never re-enter public NixOS modules, host templates, or host generators.

## Workflow/Session IDs

- Session: `Simurg@gemini/antigravity#d1c55c11`
- Branch: `feat/m0-sterile-identity`
- PRD: `.agent/PROJECT-MULTIUSER-RBAC-PRD.md` (Slice M0)

## Delegation Decision

- Author lane: `gemini` (bounded 14-file slice: `oncalld.nix` parametrization, 6 Nix service module comment/example scrubs, `ouros-host-init` docstring scrub, `check-no-hardcoded-identity.sh` ratchet + tests + CI/mutation registration + evidence).
- Reviewer lane: independent (`codex,sonnet,opus` via `aq-land`).

## Commands Executed

```bash
REPO_ROOT=/home/hyperd/Documents/NixOS-Dev-Quick-Deploy bash scripts/governance/tier0.d/check-no-hardcoded-identity.sh
bash -n scripts/governance/tier0.d/check-no-hardcoded-identity.sh
shellcheck scripts/governance/tier0.d/check-no-hardcoded-identity.sh
python3 scripts/testing/test-oncalld-nix-module.py
python3 scripts/testing/test-no-hardcoded-identity-ratchet.py
ruff check scripts/deploy/ouros-host-init scripts/testing/test-oncalld-nix-module.py scripts/testing/test-no-hardcoded-identity-ratchet.py
basedpyright scripts/deploy/ouros-host-init scripts/testing/test-no-hardcoded-identity-ratchet.py
nix fmt -- --ci nix/modules/services/oncalld.nix
ALLOW_EVAL_SURFACE_EDIT=1 scripts/governance/tier0-validation-gate.sh --pre-commit
```

## Validation Evidence

### Pre-Fix Failure Evidence (against `origin/main`)

```text
$ REPO_ROOT=/home/hyperd/Documents/NixOS-Dev-Quick-Deploy bash scripts/governance/tier0.d/check-no-hardcoded-identity.sh
[tier0.d/check-no-hardcoded-identity] FAIL: hardcoded personal identity found in sterile paths:
  nix/modules/services/oncalld.nix:92-97,160 (tmpfiles + User = "hyperd")
  nix/modules/services/mcp-servers.nix, compute-fabric.nix, agent-reap.nix, data-retention.nix, autonomous-improvement.nix, crowdsec.nix (25 legacy hyperd comments/examples)
  scripts/deploy/ouros-host-init:6 (docstring reference)
```

### Post-Fix Validation Evidence

```text
$ bash scripts/governance/tier0.d/check-no-hardcoded-identity.sh
[tier0.d/check-no-hardcoded-identity] PASS: zero hardcoded personal identities across 124 sterile files

$ python3 scripts/testing/test-oncalld-nix-module.py
........
Ran 8 tests in 0.001s
OK

$ python3 scripts/testing/test-no-hardcoded-identity-ratchet.py
PASS check-no-hardcoded-identity ratchet (zero-exemption, fail-closed on missing/wrong-type targets)

$ nix fmt -- --ci nix/modules/services/*.nix
formatted 7 files (0 changed)
```

## Rollback Plan

Revert the PR commit (`git revert <sha>`); `services.aiOncalld.user` defaults to `config.mySystem.primaryUser`, preserving identical runtime behavior on existing deployments.

## Residual Risk

Legacy `scripts/` tests and `nix/hosts/hyperd/` remain tracked until Slices M1/M3 introduce `mySystem.users` and decouple local host configs into `/etc/ouros/`.

## Hint Feedback

No harness hint friction; `test-tier0d-gate-mutation.py` (`COVERED_ELSEWHERE`) caught missing gate registration immediately at Tier-0.
