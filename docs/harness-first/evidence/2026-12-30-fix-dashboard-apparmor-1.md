## Objective

Require exactly one read-only rule per requested path in command-center-dashboard-api and retain the original assertions.

## Workflow/Session IDs

FIX-DASHBOARD-APPARMOR-1-R2 / codex-20261230-160843-20egx2

## Delegation Decision

The headless delegate ran local checks. The orchestrator owns review and integration.

## Commands Executed

```sh
git diff origin/main..delegate/codex-20261230-150542-9nago6 -- nix/modules/services/mcp-servers.nix
git rev-parse origin/main:nix/modules/services/mcp-servers.nix
git hash-object nix/modules/services/mcp-servers.nix
python3 -B -m unittest scripts/testing/test-dashboard-apparmor-rules.py
python3 -m unittest scripts/testing/test-dashboard-apparmor-rules.py && nix-instantiate --parse nix/modules/services/mcp-servers.nix >/dev/null
```

## Validation Evidence

Before the fix both module hashes matched origin/main at `bf4077671ca5d253d4be575ba9dbb8b2d9b91dd3`. The updated test reported four missing rules.

```
- []
+ [['/home/${cfg.primaryUser}/.config/git/ignore', 'r,']]
Ran 2 tests in 0.010s

FAILED (failures=4)
```

After applying the four rules, unittest printed the following output and the Nix parser exited 0 with stdout redirected.

```
..
----------------------------------------------------------------------
Ran 2 tests in 0.005s

OK
```

## Rollback Plan

Revert the profile and test changes together. If deployed, reload the previous policy through the normal deployment process.

## Residual Risk

The checks cover source text and Nix syntax. Runtime enforcement remains unverified.

## Hint Feedback

Matching module hashes established the baseline without replacing the working file.
