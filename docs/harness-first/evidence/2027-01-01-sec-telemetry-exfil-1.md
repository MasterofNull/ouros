## Objective

Disable Claude telemetry and flag excessive uploads or disproportionate outbound traffic.

## Workflow/Session IDs

SEC-HARDEN-TELEMETRY-EXFIL-1 · Codex session 2027-01-01 15:26:38

## Delegation Decision

The delegated slice covers session settings, the launcher, volume evaluation and CI registration.

## Commands Executed

```sh
alejandra -c nix/*/base.nix
bash -n scripts/ai/delegate-to-claude
python3 -m py_compile scripts/ai/lib/remote_lane_egress.py scripts/testing/test-sec-telemetry-exfil.py
python3 scripts/testing/test-remote-lane-egress.py
python3 scripts/testing/test-sec-telemetry-exfil.py
python3 scripts/governance/ouros-preflight --json
```

## Validation Evidence

Alejandra reported “Your code complies with the Alejandra style.” Bash syntax and Python compilation exited 0.

```text
 Ran 18 tests in 0.005s

OK
Ran 4 tests in 0.185s

OK
```

Preflight exited 0 with `"ok": true`.

## Rollback Plan

Restore the four edited files from the baseline and archive the new test, registration and evidence together.

## Residual Risk

The check-volume CLI accepts transfer counters and exits 2 on hold. Live enforcement and session activation remain unverified.

## Hint Feedback

The tests-aq entry groups tests and paths under append_checks.
