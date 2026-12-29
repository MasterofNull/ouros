# NETWATCH-4

## Objective

Install the pure-std CLI unconditionally, gate monitoring on cfg.enable and expose the package to the dashboard and AppArmor.

## Workflow/Session IDs

NETWATCH-4 / codex-20261229-113709-qlov5p

## Delegation Decision

Direct orchestrator assignment. Integration review remains with the orchestrator.

## Commands Executed

```sh
python3 scripts/testing/test-netwatch-nix-module.py
./scripts/testing/check-package-count-drift.sh
./scripts/testing/check-package-count-drift.sh --write-baseline
./scripts/testing/check-package-count-drift.sh
nix-instantiate --parse nix/modules/security/netwatch.nix > /dev/null
nix-instantiate --parse nix/modules/services/command-center-dashboard.nix > /dev/null
nix-instantiate --parse nix/modules/services/mcp-servers.nix > /dev/null
cargo test --manifest-path crates/ouros-netwatch/Cargo.toml
bash scripts/governance/tier0.d/check-suspend-resume-contract.sh
```

## Validation Evidence

Absolute checkout paths replaced with [checkout]. The initial drift check exited 1. All subsequent checks exited 0. Parse output went to /dev/null.

```text
Netwatch checks passed
Package count drift detected against baseline: [checkout]/config/package-count-baseline.json
Diff:
--- [checkout]/config/package-count-baseline.json	2026-12-29 11:37:13.084726636 -0800
+++ /tmp/tmp.clEylhp3nn	2026-12-29 11:38:14.550129729 -0800
@@ -1,17 +1,17 @@
 {
   "nixosTargets": {
-    "<user>-ai-dev": 548,
-    "<user>-gaming": 340,
-    "<user>-minimal": 217,
-    "ouros-install-vm-ai-dev": 521,
-    "ouros-install-vm-gaming": 301,
-    "ouros-install-vm-luks": 354,
-    "ouros-install-vm-minimal": 176,
-    "ouros-install-vm-plain": 353,
-    "ouros-vm": 354,
-    "ouros-vm-ai-dev": 522,
-    "ouros-vm-gaming": 302,
-    "ouros-vm-minimal": 178
+    "<user>-ai-dev": 549,
+    "<user>-gaming": 341,
+    "<user>-minimal": 218,
+    "ouros-install-vm-ai-dev": 522,
+    "ouros-install-vm-gaming": 302,
+    "ouros-install-vm-luks": 355,
+    "ouros-install-vm-minimal": 177,
+    "ouros-install-vm-plain": 354,
+    "ouros-vm": 355,
+    "ouros-vm-ai-dev": 523,
+    "ouros-vm-gaming": 303,
+    "ouros-vm-minimal": 179
   },
   "homeTargets": {
     "aqosvm": 81,
@@ -21,26 +21,26 @@
     "<user>-<user>": 82
   },
   "combinedTargets": {
-    "<user>-ai-dev": 630,
-    "<user>-gaming": 422,
-    "<user>-minimal": 299,
-    "ouros-install-vm-ai-dev": 602,
-    "ouros-install-vm-gaming": 382,
-    "ouros-install-vm-luks": 435,
-    "ouros-install-vm-minimal": 257,
-    "ouros-install-vm-plain": 434,
-    "ouros-vm": 435,
-    "ouros-vm-ai-dev": 603,
-    "ouros-vm-gaming": 383,
-    "ouros-vm-minimal": 259
+    "<user>-ai-dev": 631,
+    "<user>-gaming": 423,
+    "<user>-minimal": 300,
+    "ouros-install-vm-ai-dev": 603,
+    "ouros-install-vm-gaming": 383,
+    "ouros-install-vm-luks": 436,
+    "ouros-install-vm-minimal": 258,
+    "ouros-install-vm-plain": 435,
+    "ouros-vm": 436,
+    "ouros-vm-ai-dev": 604,
+    "ouros-vm-gaming": 384,
+    "ouros-vm-minimal": 260
   },
   "summary": {
     "nixosTargetCount": 12,
     "homeTargetCount": 5,
     "systemPackages": {
-      "min": 176,
-      "max": 548,
-      "avg": 347.17
+      "min": 177,
+      "max": 549,
+      "avg": 348.17
     },
     "homePackages": {
       "min": 81,
@@ -48,9 +48,9 @@
       "avg": 81.40
     },
     "combinedPackages": {
-      "min": 257,
-      "max": 630,
-      "avg": 428.42
+      "min": 258,
+      "max": 631,
+      "avg": 429.42
     }
   }
 }
If this drift is expected, refresh baseline with:
  ./scripts/testing/check-package-count-drift.sh --write-baseline
Wrote package counts to [checkout]/config/package-count-baseline.json
Baseline refreshed: [checkout]/config/package-count-baseline.json
Package count baseline check passed.
   Compiling ouros-netwatch v0.1.0 ([checkout]/crates/ouros-netwatch)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.68s
     Running unittests src/lib.rs (target/debug/deps/ouros_netwatch-f80d783d27797995)

running 5 tests
test missing ... ok
test hardened ... ok
test review_cases ... ok
test sockets ... ok
test rules ... ok

test result: ok. 5 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

     Running unittests src/main.rs (target/debug/deps/ouros_netwatch-3d8562539ddb9c62)

running 0 tests

test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

   Doc-tests ouros_netwatch

running 0 tests

test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

PASS: suspend/resume contract valid for 10 workloads
PASS: 4 adversarial suspend/resume cases fail closed
[tier0.d/check-suspend-resume-contract] PASS: staged suspend/resume workload contract is valid
```

## Rollback Plan

Revert the package, dashboard and policy changes together with the baseline and module test.

## Residual Risk

Runtime execution under the enforced dashboard profile remains unverified.

## Hint Feedback

Read the module directly from the merge commit tree to preserve Tetragon indentation.
