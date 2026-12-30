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

## Zero-Cemented-Systems Policy (Active + Shipped Re-Evaluation)

On each new Claim Card or expired review interval, run
`ouros-frontier-triage --reeval-all --include-shipped --json`.
Review fast-moving AI, security, crypto and formal surfaces every 30 days
and core OS and Nix plumbing every 90 days.

Audit active PRDs and waves, shipped and completed PRDs and past decisions,
live shipped implementations in `config/activation-manifest.json` and their
subsystems, and entries in `.agent/WORKAROUND-REGISTER.md`.

Use `--trigger-pivots --include-shipped` to draft revisions for independent review.
Paper evidence requires a shadow bake-off.

**Grounded-Truth Proof Gate** — A `REOPEN_SUPERSEDE` proposal may replace a
shipped implementation only after beating its baseline on live ground truth
through ouros-grade, formal proof or an ouros-vm bake-off. Record failed
challenges in `rejections[]` with a reason and recheck trigger.

## SOTA RSI Safeguards (Anti-Goodhart & Constitutional Bounds)

1. Keep holdout oracles immutable. Separate training and candidate selection from ouros-holdout-verify. Restrict access to examples and release aggregate results only.
2. Compare matched control and treatment traffic for 24–72 hours after merge. Attribute regressions to the change before triggering automatic rollback under preauthorized limits. Escalate ambiguous results.
3. Require replicated effects and ouros-conformal-gate uncertainty bounds against a predefined improvement threshold. Never pivot on $N=1$ noise.
4. Require Lean 4 Authority.lean proofs, check-anti-gaming and ouros-netwatch egress enforcement. Reject authority expansion or failed checks.
5. Cap RSI at 20% of weekly tokens and slices independently. Require payback in under 30 days.
6. Optimize human-intent yield first. Track owner corrections and reworked outcomes per completed request against a stable baseline.
7. Compare Pareto fitness across yield, correctness, security, latency and simplicity. Reject dominated changes and preserve constitutional limits across tradeoffs.
