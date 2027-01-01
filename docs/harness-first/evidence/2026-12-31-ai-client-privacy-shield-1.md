## Objective

Reduce AI client telemetry and device identification.

## Scope

Nine RPZ domains, session opt-outs, audit watches, bubblewrap CLI and CI import checks. No new units. Live sandbox execution passed.

The validated RPZ source list in `config/privacy/ai-telemetry-blocklist.txt` is ready for Unbound wiring. Host DNS enforcement is deferred until 2027-01-15 for the Unbound module hookup and live DNS verification under Rules 15 and 23.

## Verification

Both commands exited 0. The standalone guard emitted no output.

```text
python3 scripts/testing/test-ai-client-privacy-shield.py
{'accepted': 9, 'rejected': 0, 'output': '/tmp/tmppau39pak/zone'}
PASS synthetic machine-id, writable /tmp, hidden ~/.ssh
PASS home CLI and hidden SSH
PASS RPZ
PASS jail dry run
PASS mixed import, dynamic import, comments, docstrings and root tests
PASS SDK guard and rejection
PASS Nix declarations
bash scripts/governance/tier0.d/check-no-covert-telemetry.sh
```
