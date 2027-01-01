# FIX-NIXPKGS-2705-BUILD-1

- pip-audit 2.10.1 requires flit_core >=3.2,<4 for its build. The audit service raises the upper bound to <5 to accept nixpkgs flit_core 4.2.0.
- pytest 9.2.0 removed _pytest.python_api, which breaks the tests of pytest-test-utils 0.1.0, a transitive dependency of dvc. The Python overlay disables checks for that package.
- better-sqlite3 11.10.0 uses the V8 External API changed in Node.js 26. The promptfoo override builds with Node.js 22.

Both evaluations exited 0 with a temporary Nix cache. Package builds were outside this check.

```text
nix eval --raw .#nixosConfigurations.hyperd-ai-dev.config.system.build.toplevel.drvPath
/nix/store/az1pmcqk6aqs9l71172aphn9w2y8bhlj-nixos-system-hyperd-27.05.20261229.23ab1ab.drv
nix eval --raw .#homeConfigurations.hyperd.activationPackage.drvPath
/nix/store/fpj1ai7lfqq97frrmdgla387aqmq42hv-home-manager-generation.drv
```
