## Objective

Preserve GnuTLS cache reuse and evaluate the VM without import from derivation.

## Workflow/Session IDs

FIX-UNBOUND-LEAF-1-R4 · codex-20261230-160449-qk6wxv

## Delegation Decision

One Codex delegate handled the five files. The orchestrator owns review and integration.

## Commands Executed

```sh
python3 -m unittest scripts/testing/test-security-fixes-overlay-cache-safe.py
bash scripts/governance/tier0.d/check-grype-ignore-expiry.sh --pre-commit
bash scripts/governance/tier0.d/check-ci-test-coverage.sh
XDG_CACHE_HOME=/tmp/unbound-r5-nix nix eval --offline --option allow-import-from-derivation false --raw .#nixosConfigurations.ouros-vm-ai-dev.config.system.build.toplevel.drvPath
```

## Validation Evidence

### Origin/main overlay failure

```text
..F
======================================================================
FAIL: test_unbound_uses_nixpkgs (<run_path>.SecurityOverlayTest.test_unbound_uses_nixpkgs)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "scripts/testing/test-security-fixes-overlay-cache-safe.py", line 13, in test_unbound_uses_nixpkgs
    self.assertNotRegex(overlay, r'(?m)^\s*"?unbound"?\s*=')
    ~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: Regex matched: '  unbound =' matches '(?m)^\\s*"?unbound"?\\s*=' in '# Declarative security fixes overlay.\n# Governed by Rule 19 (Root-Cause Discipline) — zero suppression in .grype.yaml;\n# addresses CVEs in the NixOS closure at package definition level.\n#\n# Fixes:\n# - Alert #2916 [HIGH]: CVE-2026-103484 (pgvector 0.8.2 -> 0.8.7)\n#   Fixes out-of-bounds write in IVFFlat index build leading to arbitrary code execution.\n# - Alert #2917 [LOW]:  CVE-2026-106587 (openssh 10.5p1 -> 10.6p1)\n#   Fixes configuration option "none" treated as filename in sshd.\n# - Unbound security fixes (1.26.2 -> 1.26.3) for vulnerable DNS resolver dependencies.\nfinal: prev: let\n  # Floors only (policy): each override applies solely while nixpkgs ships an older version.\n  inherit (prev) lib;\n  pgvectorStale = lib.versionOlder prev.postgresql_17.pkgs.pgvector.version "0.8.7";\n  opensshStale = lib.versionOlder prev.openssh.version "10.6p1";\n  newPgvector =\n    if !pgvectorStale\n    then prev.postgresql_17.pkgs.pgvector\n    else\n      prev.postgresql_17.pkgs.pgvector.overrideAttrs (_old: {\n        version = "0.8.7";\n        src = final.fetchFromGitHub {\n          owner = "pgvector";\n          repo = "pgvector";\n          tag = "v0.8.7";\n          hash = "sha256-YYXz8zqiuqYWpJwImAhMry/QTLHKOP5MzuY0Of+aflc=";\n        };\n      });\nin {\n  unbound =\n    if lib.versionOlder prev.unbound.version "1.26.3"\n    then\n      prev.unbound.overrideAttrs (_old: rec {\n        version = "1.26.3";\n        src = final.fetchurl {\n          url = "https://nlnetlabs.nl/downloads/unbound/unbound-${version}.tar.gz";\n          hash = "sha256-ml2SDZv7/aVhqeFPrShvPXaQbQN8WhUsdciVU52l3wQ=";\n        };\n      })\n    else prev.unbound;\n\n  postgresql_17 =\n    if !pgvectorStale\n    then prev.postgresql_17\n    else\n      prev.postgresql_17\n      // {\n        pkgs =\n          prev.postgresql_17.pkgs\n          // {\n            pgvector = newPgvector;\n          };\n        withPackages = f: prev.postgresql_17.withPackages (ps: f (ps // {pgvector = newPgvector;}));\n      };\n\n  postgresql =\n    if !pgvectorStale\n    then prev.postgresql\n    else final.postgresql_17;\n\n  postgresqlPackages =\n    if !pgvectorStale\n    then prev.postgresqlPackages\n    else final.postgresql_17.pkgs;\n\n  openssh =\n    if !opensshStale\n    then prev.openssh\n    else\n      prev.openssh.overrideAttrs (_old: rec {\n        version = "10.6p1";\n        src = final.fetchurl {\n          url = "mirror://openbsd/OpenSSH/portable/openssh-${version}.tar.gz";\n          hash = "sha256-qdyVZd/+hkD2TYY80poyvEo9vewFZqf8RMXW7nZ9Xzk=";\n        };\n      });\n\n  # xdg-desktop-portal: integration tests (test_notification.py sound_fd and dynamiclauncher)\n  # require a live desktop session and fail in headless container/CI build sandboxes.\n  xdg-desktop-portal = prev.xdg-desktop-portal.overrideAttrs (_old: {\n    doCheck = false;\n  });\n}\n'

----------------------------------------------------------------------
Ran 3 tests in 0.113s

FAILED (failures=1)
```

### Post-fix tests

```text
...
----------------------------------------------------------------------
Ran 3 tests in 0.095s

OK
```

### Grype expiry

```text
[tier0.d/check-grype-ignore-expiry] PASS (--pre-commit, 70 ignores, 0 warned)
```

### CI coverage

```text
[tier0.d/check-ci-test-coverage] PASS (1055 tests: 967 declared, 88 exempt)
```

### Offline non-IFD evaluation

```text

unpacking 'github:nix-community/impermanence/2d2055b71d42671d37737ca52deb45851d4ed51b?narHash=sha256-lKaNbpmwVoKm6Red1AC3L2KWmRzlu0KhtDoz3nF4Xxk%3D' into the Git cache...
unpacking 'github:numtide/llm-agents.nix/7d5bc99b10c70416faeb2003124c8c4defaee5f2?narHash=sha256-MS3aw4UQtPSK85AXI%2B59ND6oyNSQL6DNlGU7KAcAvn8%3D' into the Git cache...
unpacking 'github:openclaw/nix-openclaw/bfecef4e2ab48e4afc6ade2aa24f8563068404ff?narHash=sha256-B%2B1Ag%2BGDdkZ24bX19D9IeKLn/JEnlG0T/XYEZkaOndE%3D' into the Git cache...
unpacking 'github:openclaw/nix-openclaw-tools/bfa3800fd48d583f0093922570375b5ca88fa882?narHash=sha256-AHVjucB23bdMSpK5KhktE%2BDoLWrB2sz6h/5EGRPFEXw%3D' into the Git cache...
/nix/store/ar1jr00gz6fpxw9dyz8j09ydgvhyqrza-nixos-system-ouros-vm-26.11.20261220.1fbe61b.drv
```

## Rollback Plan

Revert the five-file change together. Restoring the override invalidates downstream caches.

## Residual Risk

The transitive Unbound dependency remains exposed to CVE-2026-133557 and CVE-2026-133569 pending nixpkgs 1.26.3 or later. The requested January 30 expiry is 31 days after December 30, one day beyond the 30-day limit.

## Hint Feedback

The supplied diagnosis identified the GnuTLS dependency and the offline evaluation command. The evaluation returned a derivation path.
