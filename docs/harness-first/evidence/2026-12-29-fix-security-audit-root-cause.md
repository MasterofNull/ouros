# Security audit host resolution

## Objective
Restore host discovery. The packaged source omitted nix/hosts and the service supplied no explicit host. The audit now forwards the configured host after the output path when its directory exists. Removed the obsolete diskcache exception and closed WR-SEC-2.

## Workflow/Session IDs
codex-20261229-121327-gw4s03

## Delegation Decision
Direct orchestrator assignment.

## Commands Executed
Exit 0. Repository paths redacted as [repo].

```sh
bash -n scripts/security/security-audit.sh && bash scripts/testing/test-security-audit-gate.sh && python3 scripts/testing/test-secrets-rotation-plan.py && nix-instantiate --parse nix/modules/services/mcp-servers.nix && python3 -c 'import json; d=json.load(open("config/security-exceptions.json")); ids=[e["id"] for e in d["exceptions"]]; assert "CVE-2026-137940" in ids and "PYSEC-2026-2447" not in ids, ids; print("exceptions OK:", ids)'
```

## Validation Evidence
```text
PASS: audit host wiring
case pip/missing: status=degraded exit=3
case pip/nonzero: status=degraded exit=3
case pip/empty: status=degraded exit=3
case pip/malformed: status=degraded exit=3
case pip/emptyobj: status=degraded exit=3
case pip/unknown: status=degraded exit=3
case pip/nocov: status=degraded exit=3
case pip/nocov2: status=degraded exit=3
case pip/nocov3: status=degraded exit=3
case pip/nocov4: status=degraded exit=3
case pip/nocov5: status=degraded exit=3
case pip/nocov6: status=degraded exit=3
case npm/missing: status=degraded exit=3
case npm/nonzero: status=degraded exit=3
case npm/empty: status=degraded exit=3
case npm/malformed: status=degraded exit=3
case npm/emptyobj: status=degraded exit=3
case npm/unknown: status=degraded exit=3
case npm/nocov: status=degraded exit=3
case npm/nocov2: status=degraded exit=3
case npm/nocov3: status=degraded exit=3
case npm/nocov4: status=degraded exit=3
case npm/nocov5: status=degraded exit=3
case npm/nocov6: status=degraded exit=3
case dashboard/missing: status=degraded exit=3
case dashboard/nonzero: status=findings exit=3
case dashboard/empty: status=degraded exit=3
case dashboard/malformed: status=degraded exit=3
case dashboard/emptyobj: status=degraded exit=3
case dashboard/unknown: status=degraded exit=3
case dashboard/nocov: status=degraded exit=3
case dashboard/nocov2: status=degraded exit=3
case dashboard/nocov3: status=degraded exit=3
case dashboard/nocov4: status=degraded exit=3
case dashboard/nocov5: status=degraded exit=3
case dashboard/nocov6: status=degraded exit=3
case secrets/missing: status=degraded exit=3
case secrets/nonzero: status=findings exit=3
case secrets/empty: status=degraded exit=3
case secrets/malformed: status=degraded exit=3
case secrets/emptyobj: status=degraded exit=3
case secrets/unknown: status=degraded exit=3
case secrets/nocov: status=degraded exit=3
case secrets/nocov2: status=degraded exit=3
case secrets/nocov3: status=degraded exit=3
case secrets/nocov4: status=degraded exit=3
case secrets/nocov5: status=degraded exit=3
case secrets/nocov6: status=degraded exit=3
case pip/partial-skip-not-allowlisted: status=degraded exit=3
case pip/partial-skip-allowlisted: status=ok exit=0
case pip/allowlist-entry-without-reason: exit=3
case pip/-r-only-empty-report: status=degraded exit=3
case pip/-r-with-audited-deps: status=ok exit=0
case pip/cyclic-include-empty-report: exit=3
case pip/constraint-only-no-requirements: status=ok exit=0
case pip/editable-only-empty-report: status=degraded exit=3
case npm/no-lockfile-not-allowlisted: status=degraded exit=3
case npm/no-lockfile-allowlisted: status=ok exit=0
case npm/no-lockfile-entry-without-reason: exit=3
case dashboard+secrets/stale-prior-report: exit=3
case secrets/planning_required (valid, informational): status=ok exit=0
PASS: security-audit gate blocks on seeded finding, passes clean, flags no-coverage as degraded
PASS: secrets rotation plan regression
nix-instantiate --parse nix/modules/services/mcp-servers.nix >/dev/null (exit 0)
exceptions OK: ['PYSEC-2026-3740', 'CVE-2026-137940']
```

## Rollback Plan
Revert the host wiring and matching regression together. Keep the expired exception removed.

## Residual Risk
Live service execution remains unverified. Missing host directories retain automatic inference.

## Hint Feedback
Check the packaged source tree when local host discovery succeeds but service discovery fails.
