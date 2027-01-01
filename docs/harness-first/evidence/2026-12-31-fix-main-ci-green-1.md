# FIX-MAIN-CI-GREEN-1

```text
$ python3 scripts/testing/test-system-maintenance-health.py
..........Executing <Task pending name='Task-6' coro=<TestMaintenanceCoverage.test_dashboard_brief() running at /home/hyperd/Documents/ouros/.agents/delegation/worktrees/codex-20261231-210343-ih1wru/scripts/testing/test-system-maintenance-health.py:290> wait_for=<Future pending cb=[_chain_future.<locals>._call_check_cancel() at /nix/store/i3jcwzzrlaha4gn5ir6vhgpfhcck3d0f-python3-3.14.11-env/lib/python3.14/asyncio/futures.py:393, Task.task_wakeup()] created at /nix/store/i3jcwzzrlaha4gn5ir6vhgpfhcck3d0f-python3-3.14.11-env/lib/python3.14/asyncio/base_events.py:466> cb=[_run_until_complete_cb() at /nix/store/i3jcwzzrlaha4gn5ir6vhgpfhcck3d0f-python3-3.14.11-env/lib/python3.14/asyncio/base_events.py:181] created at /nix/store/i3jcwzzrlaha4gn5ir6vhgpfhcck3d0f-python3-3.14.11-env/lib/python3.14/asyncio/runners.py:110> took 1.560 seconds
..
----------------------------------------------------------------------
Ran 12 tests in 5.598s

OK
```

```text
$ python3 scripts/testing/test-tier0d-gate-mutation.py
PASS check-canon-drift.sh :: good: in-sync canon blocks pass (rc=0)
PASS check-canon-drift.sh :: bad: edited text inside a canon block (rc=1)
PASS check-agent-instruction-parity.sh :: good: all required blocks + lane region (rc=0)
PASS check-agent-instruction-parity.sh :: bad: required canon block marker removed (rc=1)
PASS check-agent-instruction-parity.sh :: bad: lane region over its byte budget (rc=1)
PASS check-pin-manifest.sh :: good: every hand pin listed (rc=0)
PASS check-pin-manifest.sh :: bad: pkgs pin missing from manifest (rc=1)
PASS check-pin-manifest.sh :: bad: nvfetcher section without update line (rc=1)
PASS check-pin-manifest.sh :: bad: registry pin without update_plan (rc=1)
PASS check-pin-manifest.sh :: bad: update_plan names missing nvfetcher section (rc=1)
PASS check-pin-manifest.sh :: bad: update workflow file missing (rc=1)
PASS check-pin-manifest.sh :: good: past review-by only warns (Rule 19) (rc=0)
PASS check-instruction-budget.sh :: good: five files under 200 lines (rc=0)
PASS check-instruction-budget.sh :: bad: CLAUDE.md at 201 lines (rc=1)
PASS check-instruction-budget.sh :: bad: required instruction file missing (rc=1)
PASS check-rust-toolchain-pin.sh :: good: CI, rust-toolchain.toml and flake agree (rc=0)
PASS check-rust-toolchain-pin.sh :: good: inline YAML comment after the version (rc=0)
PASS check-rust-toolchain-pin.sh :: bad: rust-toolchain.toml missing (rc=1)
PASS check-rust-toolchain-pin.sh :: bad: commented-out toolchain input (rc=1)
PASS check-rust-toolchain-pin.sh :: bad: job runs cargo with no pinned toolchain (rc=1)
PASS check-rust-toolchain-pin.sh :: bad: nix present but flake eval fails (rc=1)
PASS check-rust-toolchain-pin.sh :: bad: CI toolchain floats (no toolchain input) (rc=1)
PASS check-rust-toolchain-pin.sh :: bad: rust-toolchain.toml differs from flake (rc=1)
PASS check-commit-evidence-warn.sh :: good: message with review trailers is silent (rc=0)
PASS check-commit-evidence-warn.sh :: warn-class: message without trailers warns (never blocks) (rc=0)
PASS check-config-contracts.sh :: good: registered switchboard config validates (rc=0)
PASS check-config-contracts.sh :: bad: registered config violates its schema (rc=1)
PASS check-deleted-links.sh :: good: deleting an unreferenced doc passes (rc=0)
PASS check-deleted-links.sh :: bad: deleting a doc that is still linked (rc=1)
PASS check-dependency-cve.sh :: good: audit reports no high/critical (rc=0)
PASS check-dependency-cve.sh :: bad: audit reports a high CVE in a modified manifest (rc=1)
PASS check-dependency-cve.sh :: bad: audit reports a critical CVE (rc=1)
PASS check-contracts.sh :: good: staged tree with no boundary violation (rc=0)
PASS check-contracts.sh :: bad: staged unannotated dynamic call in scanned scope (rc=1)
PASS check-contracts.sh :: bad: checker unavailable fails closed (rc=1)
PASS check-owned-scope.sh :: good: change inside the owned path (rc=0)
PASS check-owned-scope.sh :: bad: change outside the owned path (rc=1)
PASS check-owned-scope.sh :: bad: validator unavailable fails closed (rc=1)
PASS check-pm-tracker.sh :: bad: unparseable plan tracker.json (rc=1)
PASS check-pm-tracker.sh :: good: no plan trackers and a valid owner-acceptance baseline (rc=0)
PASS check-pm-tracker.sh :: bad: projector missing is a FAIL, never a skip (rc=1)
PASS check-shallow-repo.sh :: good: full clone passes (rc=0)
PASS check-shallow-repo.sh :: warn-class: shallow clone warns (never blocks) (rc=0)
PASS check-sops-sync.sh :: good: every declared secret is in the SOPS file (rc=0)
PASS check-sops-sync.sh :: bad: declared secret missing from the SOPS file (rc=1)
PASS check-sops-sync.sh :: bad: required API key stored as empty ciphertext (rc=1)
PASS check-suspend-resume-contract.sh :: good: contract valid, no new unit (rc=0)
PASS check-suspend-resume-contract.sh :: bad: new systemd service without a staged contract update (rc=1)
PASS check-suspend-resume-contract.sh :: good: new systemd service with the contract staged (rc=0)
PASS check-tool-pins-skew.sh :: good: pins present and python >= 3.11 (rc=0)
PASS check-tool-pins-skew.sh :: bad: config/tool-pins.json missing (rc=1)
PASS check-tool-pins-skew.sh :: bad: python below the 3.11 floor (rc=1)
PASS check-required-checks-parity.sh :: good: file equals the readable policy (rc=0)
PASS check-required-checks-parity.sh :: bad: file lists a check the policy lacks (rc=1)
PASS check-required-checks-parity.sh :: bad: empty required list (rc=1)
PASS check-agent-auth-policy.sh :: good: shipped policy passes the lint (rc=0)
PASS check-agent-auth-policy.sh :: bad: class grants an undeclared scope (rc=1)
PASS check-agent-auth-policy.sh :: bad: scope without guidance (rc=1)
gate-mutation: 58/58 passed, 0 skipped, 0 failed; 18 gates mutated here, 31 covered elsewhere
```

```text
$ bash scripts/governance/tier0.d/check-contracts.sh
[tier0.d/check-contracts] PASS: contracts (29 decisions, 2 endpoints, 9 tools, 349 exceptions; base ratchet applied)
[tier0.d/check-contracts] PASS: boundaries (0 files scanned, 0 calls within the dated baseline, 0 new violations)
```

```text
$ python3 -m py_compile scripts/testing/test-system-maintenance-health.py scripts/testing/test-tier0d-gate-mutation.py scripts/ai/aq-pivot-brief

```

```text
$ bash -n scripts/governance/tier0.d/check-contracts.sh

```
