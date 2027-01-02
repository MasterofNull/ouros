## Objective
Keep shell interpreters out of the Sniffnet capability path.

## Scope Lock
Desktop wrappers, their regression test, tests-aq registration and this evidence.

## Workflow/Session IDs
FIX-SNIFFNET-CAP-1-R3 · codex-20261230-173257-i3hvsz

## Delegation Decision
Bounded implementation with independent review by the orchestrator.

## Commands Executed

```sh
python3 scripts/testing/test-desktop-raw-net-wrappers.py
bash scripts/governance/tier0.d/check-ci-test-coverage.sh
bash scripts/governance/check-script-header-standards.sh
nix-instantiate --parse nix/modules/roles/desktop.nix >/dev/null
python3 -m py_compile scripts/testing/test-desktop-raw-net-wrappers.py
```

## Validation Evidence
The standalone parse and compilation passed. The traceback uses a repository-relative path. The header check passed in both runs.

### pre-fix

```text
.F
======================================================================
FAIL: test_sniffnet (__main__.DesktopWrappers.test_sniffnet)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "scripts/testing/test-desktop-raw-net-wrappers.py", line 16, in test_sniffnet
    self.assertIn('sniffnet = rawNet "${sniffnetWrapped}/bin/sniffnet";', wrappers)
    ~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: 'sniffnet = rawNet "${sniffnetWrapped}/bin/sniffnet";' not found in '\n      rawNet = source: {\n        inherit source;\n        capabilities = "cap_net_raw,cap_net_admin+eip";\n        owner = "root";\n        group = "wheel";\n        permissions = "u+rx,g+rx";\n      };\n    in {\n      bandwhich = rawNet "${pkgs.bandwhich}/bin/bandwhich";\n      trip = rawNet "${pkgs.trippy}/bin/trip";'

----------------------------------------------------------------------
Ran 2 tests in 0.140s

FAILED (failures=1)
```

```text
[tier0.d/check-ci-test-coverage] FAIL: scripts/testing/test-desktop-raw-net-wrappers.py is not a config/ci-checks.json check cmd nor a test_exempt entry
[tier0.d/check-ci-test-coverage] 1 problem(s); declare the test in config/ci-checks.json checks or add a test_exempt entry with a reason
```

```text
[script-header] PASS: header standards validated (1 files checked).
```

### post-fix

```text
..
----------------------------------------------------------------------
Ran 2 tests in 0.463s

OK
```

```text
[tier0.d/check-ci-test-coverage] PASS (1055 tests: 967 declared, 88 exempt)
```

```text
[script-header] PASS: header standards validated (1 files checked).
```

## Rollback Plan
Revert the four-file slice together to restore the prior desktop configuration.

## Residual Risk
In-process code, including a user-writable Vulkan implicit layer under `~/.local/share/vulkan`, retains Sniffnet’s file capabilities. Ambient capabilities alone do not trigger `AT_SECURE`. This risk is inherent in granting file capabilities to a GUI binary.

Runtime capability propagation and browser launch require a built desktop.

## Hint Feedback
Normalize Nix line continuations before matching wrapper arguments.
