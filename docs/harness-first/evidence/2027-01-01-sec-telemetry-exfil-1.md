## Objective

Disable Claude telemetry and flag excessive uploads or disproportionate outbound traffic.

## Workflow/Session IDs

SEC-HARDEN-TELEMETRY-EXFIL-1 · codex-20270101-152426-iql8u2

## Delegation Decision

The delegated slice covers session settings, the launcher, volume evaluation and CI registration.

## Commands Executed

```sh
alejandra -c nix/home/base.nix
bash -n scripts/ai/delegate-to-claude
python3 -m py_compile scripts/ai/lib/remote_lane_egress.py scripts/testing/test-sec-telemetry-exfil.py
python3 scripts/testing/test-remote-lane-egress.py
python3 scripts/testing/test-sec-telemetry-exfil.py
python3 scripts/governance/ouros-preflight --json
```

## Validation Evidence

Alejandra reported “Your code complies with the Alejandra style.” Bash syntax and Python compilation exited 0.

```text
Ran 18 tests in 0.019s
OK
Ran 3 tests in 0.017s
OK
```

Preflight exited 1 with `"ok": false`. The ci-coverage check reported `ValueError: config/ci-checks.d/sec-telemetry-exfil.json: invalid append fields` (path shortened).

## Rollback Plan

Restore the four edited files from the baseline and archive the new test, registration and evidence together.

## Residual Risk

The volume evaluator requires a caller supplying transfer counters. Live enforcement and session activation remain unverified.

## Hint Feedback

The CI loader rejected the requested append fields. Verify its accepted schema before registration.
