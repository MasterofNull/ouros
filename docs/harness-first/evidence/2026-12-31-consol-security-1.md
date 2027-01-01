## Objective

Promote closure-scan, cred-radar, owner-sign and advisory-sync to ouros-prefixed commands with aq compatibility.

## Workflow/Session IDs

CONSOL-SECURITY-1 R8, codex-20270101-005339-uwhirg.

## Delegation Decision

The headless delegate handled the CLI migration and focused tests. The orchestrator owns integration gates.

## Commands Executed

The transcript lists all nine checks.

## Validation Evidence

Eight checks passed. The clean layout failed because advisory_origins.py assumes four parent directories at import time.

```text
$ python3 scripts/testing/test-consol-security.py
.F
======================================================================
FAIL: test_packaged_help (__main__.SecurityCommands.test_packaged_help)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/home/hyperd/Documents/ouros/.agents/delegation/worktrees/codex-20270101-005339-uwhirg/scripts/testing/test-consol-security.py", line 38, in test_packaged_help
    self.assertEqual(result.returncode, 0, result.stderr)
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: 1 != 0 : Traceback (most recent call last):
  File "/tmp/tmpwe0a2hnu/ouros-advisory-sync", line 34, in <module>
    from advisory_origins import load_origins  # type: ignore[import-not-found]
    ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/tmp/tmpwe0a2hnu/advisory_origins.py", line 7, in <module>
    DEFAULT_ORIGINS = Path(__file__).resolve().parents[3] / "config" / "advisory-origins.json"
                      ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~^^^
  File "/nix/store/i3jcwzzrlaha4gn5ir6vhgpfhcck3d0f-python3-3.14.11-env/lib/python3.14/pathlib/__init__.py", line 68, in __getitem__
    raise IndexError(idx)
IndexError: 3


----------------------------------------------------------------------
Ran 2 tests in 0.886s

FAILED (failures=1)

exit 1
$ python3 scripts/testing/test-security-advisory-catalog.py
...
----------------------------------------------------------------------
Ran 3 tests in 1.047s

OK

exit 0
$ python3 scripts/testing/test-aq-closure-scan.py
aq-closure-scan: vulnxscan triage unavailable (exit 1); falling back to nixpkgs version comparison
aq-closure-scan: vulnxscan triage unavailable (exit 1); falling back to nixpkgs version comparison
...................
----------------------------------------------------------------------
Ran 19 tests in 0.380s

OK

exit 0
$ env XDG_CACHE_HOME=/tmp/codex-sec-cache python3 scripts/testing/test-cred-radar.py
.....
----------------------------------------------------------------------
Ran 5 tests in 6.331s

OK

exit 0
$ bash scripts/governance/tier0.d/check-ci-test-coverage.sh
[tier0.d/check-ci-test-coverage] PASS (1072 tests: 989 declared, 83 exempt)

exit 0
$ bash scripts/governance/tier0.d/check-activation-manifest.sh
[activation-manifest] deferred: Private factory CI runner for Ouroboros (2026-12-09)
[activation-manifest] deferred: operator steering queue (aq-agent-send -> control_channel -> agent_executor) (2026-11-27)
[activation-manifest] deferred: cross-lane live steering (codex, gemini, claude and direct-lane tasks) (2026-11-27)
[activation-manifest] deferred: durable runtime (idempotent effect ledger, aq-durable) (2026-10-28)
[activation-manifest] deferred: RSI convene expert rounds (Codex, Gemini, local design-only seats) (2026-11-06)
[activation-manifest] deferred: verified zstd archiver and worktree retirement CLI (aq-archive, S8) (2026-11-27)
[activation-manifest] deferred: workflow-deviation receipt broker (aq-workflow-deviation client, workflowDeviationBroker socket) (2026-12-03)
[activation-manifest] deferred: aq-decide offline retraining timer (aqDecide.train.timer) (2026-12-03)
[activation-manifest] deferred: Declarative encrypted Restic backups (mySystem.backups.restic -> services.restic.backups.ouros-state) (2026-12-25)
[activation-manifest] deferred: Declarative opt-in multi-host cluster mesh & remote GPU burst (mySystem.cluster -> /etc/ouros/cluster-gpu-nodes.json, Tailscale, nix.buildMachines) (2026-12-25)
[activation-manifest] deferred: Opt-In Fleet GitOps & Attic Binary Cache Module (mySystem.fleet.atticCache + mySystem.fleet.cominGitOps) (2026-12-25)
[activation-manifest] deferred: Declarative Ouros NetWatch Tetragon egress & /proc audit module (mySystem.security.netwatch.enable) (2026-12-28)
[activation-manifest] deferred: Optional OpenSnitch eBPF per-process egress monitor (mySystem.security.netwatch.enableOpenSnitch) (2026-12-28)
[activation-manifest] deferred: Optional /proc hidepid=2 process-visibility hardening with tetragon proc group membership (mySystem.security.netwatch.hideProcPid) (2026-12-28)
[activation-manifest] unfinished (no production consumer): 6
[activation-manifest]   unfinished: cross-lane live steering (codex, gemini, claude and direct-lane tasks)
[activation-manifest]   unfinished: aq-activation-sign owner signer (store-installed, sudo password required)
[activation-manifest]   unfinished: aq-baseline measurement snapshots (experience-capture S-M1)
[activation-manifest]   unfinished: verified zstd archiver and worktree retirement CLI (aq-archive, S8)
[activation-manifest]   unfinished: workflow-deviation receipt broker (aq-workflow-deviation client, workflowDeviationBroker socket)
[activation-manifest]   unfinished: aq-decide offline retraining timer (aqDecide.train.timer)
[activation-manifest] 58 entries, 0 fail, 0 warn

exit 0
$ bash scripts/governance/tier0.d/check-contracts.sh --ci
[tier0.d/check-contracts] PASS: contracts (29 decisions, 2 endpoints, 9 tools, 349 exceptions; base ratchet applied)
[tier0.d/check-contracts] PASS: boundaries (1579 files scanned, 709 calls within the dated baseline, 0 new violations)

exit 0
$ nix-instantiate --parse nix/modules/core/ouros-cli.nix
[Parsed expression omitted]
exit 0
$ bash scripts/governance/repo-structure-lint.sh
[repo-structure] PASS: structure policy checks passed (all).

exit 0
```

## Rollback Plan

Revert the R8 patch as a unit.

## Residual Risk

Packaged `ouros-advisory-sync` still expects `--origins` or repository configuration for full sync operations. Closure scanning requires a checkout with `flake.lock` and `.grype.yaml`.

## Hint Feedback

Exercise imports from a shallow temporary directory to detect repository path assumptions.

## R9 — 2027-01-01

All nine commands exited 0.

- `python3 scripts/testing/test-consol-security.py` — PASS. Ran 2 tests in 1.974s  OK
- `python3 scripts/testing/test-security-advisory-catalog.py` — PASS. Ran 3 tests in 1.688s  OK
- `python3 scripts/testing/test-aq-closure-scan.py` — PASS. Ran 19 tests in 0.695s  OK
- `env XDG_CACHE_HOME=/tmp/codex-sec-cache python3 scripts/testing/test-cred-radar.py` — PASS. Ran 5 tests in 7.982s  OK
- `bash scripts/governance/tier0.d/check-ci-test-coverage.sh` — PASS. [tier0.d/check-ci-test-coverage] PASS (1072 tests: 989 declared, 83 exempt)
- `bash scripts/governance/tier0.d/check-activation-manifest.sh` — PASS. [activation-manifest] 58 entries, 0 fail, 0 warn
- `bash scripts/governance/tier0.d/check-contracts.sh --ci` — PASS. [tier0.d/check-contracts] PASS: boundaries (1579 files scanned, 709 calls within the dated baseline, 0 new violations)
- `nix-instantiate --parse nix/modules/core/ouros-cli.nix` — PASS. Parsed Nix expression
- `bash scripts/governance/repo-structure-lint.sh` — PASS. [repo-structure] PASS: structure policy checks passed (all).

## R12 — 2027-01-01

All nine checks exited 0. The copied dispatcher resolved `closure-scan --help` through `OUROS_REPO_ROOT`.

```text
$ python3 scripts/testing/test-consol-security.py
.....
----------------------------------------------------------------------
Ran 5 tests in 1.902s

OK

$ python3 scripts/testing/test-security-advisory-catalog.py
...
----------------------------------------------------------------------
Ran 3 tests in 1.787s

OK

$ python3 scripts/testing/test-aq-closure-scan.py
...................
----------------------------------------------------------------------
Ran 19 tests in 0.671s

OK

$ env XDG_CACHE_HOME=/tmp/codex-sec-cache python3 scripts/testing/test-cred-radar.py
.....
----------------------------------------------------------------------
Ran 5 tests in 11.459s

OK

$ bash scripts/governance/tier0.d/check-ci-test-coverage.sh
[tier0.d/check-ci-test-coverage] PASS (1072 tests: 989 declared, 83 exempt)

$ bash scripts/governance/tier0.d/check-activation-manifest.sh
[activation-manifest] 58 entries, 0 fail, 0 warn

$ bash scripts/governance/tier0.d/check-contracts.sh --ci
[tier0.d/check-contracts] PASS: boundaries (1579 files scanned, 709 calls within the dated baseline, 0 new violations)

$ nix-instantiate --parse nix/modules/core/ouros-cli.nix
[Parsed expression omitted]

$ bash scripts/governance/repo-structure-lint.sh
[repo-structure] PASS: structure policy checks passed (all).
```
