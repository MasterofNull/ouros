---
title: Compounding ROI Priority Ladder and Friction Elimination
date: 2027-01-01
---

# Compounding ROI Priority Ladder
**Status:** Active
**Owner:** Harness operations
**Last Updated:** 2027-01-01


Choose the highest eligible tier for the next slice. Within a tier, favor the largest recurring saving per hour invested. Address active incidents and mandatory security gates immediately.

1. **Tier A — Force multipliers.** Improve CI and Merge Queue throughput, ouros-preflight, drop-in manifests, the knowledge graph, repository hygiene and local-lane graduation.
2. **Tier B — Live reliability and security.** Restore service health, close security gaps and verify recovery.
3. **Tier C — Product and UX.** Ship features and improve user journeys.

## Good friction — keep

Require independent cross-lane review, tier0 security, contract and secret gates, fail-closed `--dry-run` and ALLGREEN Merge Queue admission. Before reclaiming work, verify SHA-256 integrity and confirm the pushed revision on the remote. Stop on missing or mismatched evidence.

## Bad friction — eliminate at the root

- Validate the staged snapshot consistently to prevent staged-vs-unstaged gate traps.
- Replace conflicting monolithic manifest edits with independently owned drop-ins.
- Deduplicate CI triggers and cancel superseded runs. Reconcile zombie `merge_group` runs against active queue entries.
- Inventory stale worktrees and branches regularly. Apply reclaim checks and obtain required approval before archiving.

## Guardrails

1. **Meta-work cap.** Limit tooling and process work to 40% of total team hours per planning cycle. Record a baseline and measure the same metric afterward on comparable workloads, such as median queue wait per PR. Require both measurements for closeout.
2. **WIP and activation cap.** At five landed PRs, schedule a batch host switch. Drain the Merge Queue before switching with owner approval. Pause new admissions by ten landed PRs until activation and live verification finish.
3. **Regression prevention.** Promote every deterministic REQUEST_CHANGES defect into ouros-preflight or tier0.d/. Verify the guard rejects the failing case and accepts the correction before closing the finding.
