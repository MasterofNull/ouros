# Service sprawl guard · 2026-12-31

The baseline covers 184 distinct units. The guard took 0.221 seconds in this checkout. Python compilation and Bash syntax checks passed.

```text
$ python3 scripts/governance/ouros-service-audit --check
budgeted units 184
$ python3 scripts/governance/ouros-service-audit --self-test
self-test passed
$ time bash scripts/governance/tier0.d/check-service-sprawl-guard.sh
budgeted units 184
bash scripts/governance/tier0.d/check-service-sprawl-guard.sh  0.18s user 0.04s system 98% cpu 0.221 total
$ python3 scripts/testing/test-service-sprawl-guard.py
...
----------------------------------------------------------------------
Ran 3 tests in 0.661s

OK
budgeted units 184
self-test passed
```

## Consolidation priorities

The monitoring PRD assigns five services to `ouros-security-watch` and two to `ouros-healthd`. It keeps `ai-audit-sidecar` isolated. The active-defense timer runs every 30 seconds. Its companion relay is a candidate for the security hub’s journald feed. Review other polling matches for event-driven alternatives such as OnFailure, journald or NATS.

The largest unassigned group shares the llama name prefix. Check operational roles and isolation before considering consolidation. The scanner reads literal dotted Nix declarations and literal timer settings. Dynamic names and computed intervals require separate review.

```text
polling ai-active-defense-monitor.timer ai-prsi-rsi-dispatch.timer aq-network-policy-watchdog.timer aqos-security-credential-status.timer
relay ai-active-defense-alert-forwarder.path ai-model-import-publish.path ai-optimizer-overrides-reload.path ai-prsi-rsi-dispatch.path
consolidate monitoring ouros-security-watch ai-active-defense-alert-forwarder.service ai-active-defense-monitor.service ai-mcp-integrity-check.service ai-mcp-process-watch.service ai-npm-security-monitor.service
consolidate monitoring ouros-healthd ai-health-spider.service ai-oncalld.service
consolidate llama unassigned llama-cpp-aqdecide.service llama-cpp-embed-model-fetch.service llama-cpp-embed.service llama-cpp-kv-warm.service llama-cpp-model-fetch.service llama-cpp-resume.service llama-cpp-small-resident-model-fetch.service llama-cpp-small-resident.service llama-cpp.service
consolidate activation unassigned activation-auto-revert.service aq-activation-deployment-id.service aq-activation-keygen.service
```

## Objective

Add repo-wide systemd service sprawl audit and Tier-0 guard.

## Workflow/Session IDs

Tracked in PR metadata and `.agent/collaboration/PULSE.log`.

## Delegation Decision

Implemented via bounded Codex delegation worktree; reviewed independently via `aq-land`.

## Commands Executed

Unit tests, `ouros-preflight --json`, and `tier0-validation-gate.sh --pre-commit`.

## Validation Evidence

See verification results above and CI status checks on this PR.

## Rollback Plan

Revert this squash-merge commit on `main`.

## Residual Risk

Low; scoped to the files listed in this PR.

## Hint Feedback

No harness hint gaps observed during this slice.
