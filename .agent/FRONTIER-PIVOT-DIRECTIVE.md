# Frontier to execution

1. Discover changes in research, tools, dependencies and experiments. Record a claim card with a falsifiable claim, evidence tier, target PRDs, recheck trigger and mandatory subtraction in `supersedes`.
2. Score each factor from 1 to 5 using the measured baseline. Rank by class then by `(threat_elimination + yield_gain + complexity_deleted) / max(1, blast_radius * effort * migration_risk)`.
   - A preempt now for an active CVE, break or invalidated slice.
   - B inject next wave for proven SOTA at least 2× baseline or proven replacement of glue by a formal or native primitive.
   - C time-box a shadow bake-off in `ouros-vm` with a deadline and exit criteria.
   - D watch until `recheck_trigger` fires.
3. Before each slice and every 10 commits run `scripts/ai/ouros-frontier-triage --diff-prds`. Attach A/B actions to the affected PRD, ticket and wave. Freeze in-flight work through completion of `ouros-land` unless A applies.
4. Gate on proof. Capture baseline telemetry before pivoting and compare identical workloads for yield, failures and cost. Quarantine new supply-chain inputs until the flake is at least 48 hours old, deny-by-default `capability-intake` approves, CBOM is recorded and sandbox checks pass.
5. Institutionalize verified gains and sunset superseded code. Compress overlapping backlog tickets and workaround entries against the proof. Preserve negative results in rejections with reason and recheck trigger before reopening.
