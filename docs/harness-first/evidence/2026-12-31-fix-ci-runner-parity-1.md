# CI runner parity | 2026-12-31

## Objective

Resolve GitHub Actions failures on PR #1198 and #1197 against 40b6ec50a.

- Shard 3 ran test-golden-patterns.py on a shallow checkout. Git log --since=14.days.ago returned zero qualifying commits, producing `AssertionError: 0 not greater than 0`.
- Shard 2 hit a shared Nix tarball-cache SQLite lock race across parallel nix eval jobs in test-aqos-cosmic-iso-installer.sh.
- Shard 3 hit subprocess.TimeoutExpired after 60 seconds on cold nix eval in test-working-memory-state-permissions.py under 2-vCPU runner load.

## Workflow/Session IDs

FIX-CI-RUNNER-PARITY-1 R2, codex-20261231-234522-y5c5yu. R1 was codex-20261231-232928-x69h10.

## Delegation Decision

The delegate reproduced R1 and addressed review findings locally. The orchestrator owns integration and CI.

## Commands Executed

```sh
time python3 scripts/testing/test-golden-patterns.py
time python3 scripts/testing/test-working-memory-state-permissions.py
bash -n scripts/testing/test-aqos-cosmic-iso-installer.sh
python3 -m py_compile scripts/testing/test-{golden-patterns,working-memory-state-permissions}.py
python3 -c "import json; d=json.load(open('config/ci-checks.json')); assert 'scripts/testing/test-working-memory-state-permissions.py' in d.get('test_timeouts', {}); assert len(d['checks']) == len({c['id'] for c in d['checks']}) == 111"
bash scripts/governance/repo-structure-lint.sh
bash scripts/governance/check-script-header-standards.sh
git diff --check
```

## Validation Evidence

All commands exited zero. Golden patterns passed 7/7 in 3.944 seconds wall time using a synthetic dashboard commit. Permissions passed in 24.686 seconds wall time, confirming parent exclusion and child declaration. The configuration contains 111 unique IDs with zero duplicates. Structure lint passed and the header checker found no targets.

## Rollback Plan

Revert the three test changes and the matching timeout entry together.

## Residual Risk

ISO validation covered syntax only. Parallel GitHub Actions execution remains unverified. The 300-second file limit can expire before three evaluations each consume their 180-second allowance.

## Hint Feedback

Use a temporary Git fixture for history-dependent assertions. Isolate XDG_CACHE_HOME per test run inside its temporary directory and reuse it across the three sequential permissions evaluations. Check the file timeout alongside subprocess limits.
