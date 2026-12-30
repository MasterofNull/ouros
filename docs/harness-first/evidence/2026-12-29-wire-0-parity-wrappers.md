# Ouros CLI parity wrappers

## Objective
Expose 67 legacy commands under the Ouros prefix.

## Workflow/Session IDs
WIRE-0-PARITY-WRAPPERS

## Delegation Decision
The delegate owns the module and evidence. Integration remains with the orchestrator.

## Commands Executed
```sh
nix-instantiate --parse nix/modules/core/ouros-cli.nix >/dev/null
bash scripts/governance/tier0.d/check-sterility-leak-guard.sh --pre-commit
git diff --cached --check
```

## Validation Evidence
Parsing and the staged diff check exited zero with empty output. The collision check compared explicit names, command loop entries and generated aliases.

```
67 wrappers, 0 collisions
[tier0.d/check-sterility-leak-guard] PASS
```

## Rollback Plan
Revert the module change and rebuild the system profile.

## Residual Risk
Live parity depends on the active profile containing every target.

## Hint Feedback
The existing package generates aliases from its own aq binaries.

Package count drift check before refresh (personal identifiers redacted)

```text
Package count drift detected against baseline: config/package-count-baseline.json
Diff:
--- config/package-count-baseline.json	2026-12-30 08:58:31.786416770 -0800
+++ /tmp/tmp.vKTNLZFmWU	2026-12-30 08:59:04.621395026 -0800
@@ -1,17 +1,17 @@
 {
   "nixosTargets": {
-    "[redacted]-ai-dev": 549,
-    "[redacted]-gaming": 341,
-    "[redacted]-minimal": 218,
-    "ouros-install-vm-ai-dev": 522,
-    "ouros-install-vm-gaming": 302,
-    "ouros-install-vm-luks": 355,
-    "ouros-install-vm-minimal": 177,
-    "ouros-install-vm-plain": 354,
-    "ouros-vm": 355,
-    "ouros-vm-ai-dev": 523,
-    "ouros-vm-gaming": 303,
-    "ouros-vm-minimal": 179
+    "[redacted]-ai-dev": 550,
+    "[redacted]-gaming": 342,
+    "[redacted]-minimal": 219,
+    "ouros-install-vm-ai-dev": 523,
+    "ouros-install-vm-gaming": 303,
+    "ouros-install-vm-luks": 356,
+    "ouros-install-vm-minimal": 178,
+    "ouros-install-vm-plain": 355,
+    "ouros-vm": 356,
+    "ouros-vm-ai-dev": 524,
+    "ouros-vm-gaming": 304,
+    "ouros-vm-minimal": 180
   },
   "homeTargets": {
     "aqosvm": 81,
@@ -21,26 +21,26 @@
     "[redacted]-[redacted]": 82
   },
   "combinedTargets": {
-    "[redacted]-ai-dev": 631,
-    "[redacted]-gaming": 423,
-    "[redacted]-minimal": 300,
-    "ouros-install-vm-ai-dev": 603,
-    "ouros-install-vm-gaming": 383,
-    "ouros-install-vm-luks": 436,
-    "ouros-install-vm-minimal": 258,
-    "ouros-install-vm-plain": 435,
-    "ouros-vm": 436,
-    "ouros-vm-ai-dev": 604,
-    "ouros-vm-gaming": 384,
-    "ouros-vm-minimal": 260
+    "[redacted]-ai-dev": 632,
+    "[redacted]-gaming": 424,
+    "[redacted]-minimal": 301,
+    "ouros-install-vm-ai-dev": 604,
+    "ouros-install-vm-gaming": 384,
+    "ouros-install-vm-luks": 437,
+    "ouros-install-vm-minimal": 259,
+    "ouros-install-vm-plain": 436,
+    "ouros-vm": 437,
+    "ouros-vm-ai-dev": 605,
+    "ouros-vm-gaming": 385,
+    "ouros-vm-minimal": 261
   },
   "summary": {
     "nixosTargetCount": 12,
     "homeTargetCount": 5,
     "systemPackages": {
-      "min": 177,
-      "max": 549,
-      "avg": 348.17
+      "min": 178,
+      "max": 550,
+      "avg": 349.17
     },
     "homePackages": {
       "min": 81,
@@ -48,9 +48,9 @@
       "avg": 81.40
     },
     "combinedPackages": {
-      "min": 258,
-      "max": 631,
-      "avg": 429.42
+      "min": 259,
+      "max": 632,
+      "avg": 430.42
     }
   }
 }
If this drift is expected, refresh baseline with:
  ./scripts/testing/check-package-count-drift.sh --write-baseline
```

After refresh

```text
Package count baseline check passed.
```
