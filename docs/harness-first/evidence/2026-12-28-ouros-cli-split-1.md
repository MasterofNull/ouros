# OUROS-CLI-SPLIT-1

MONOLITHIC-BRANDING-CLI-HOTSPOT put every CLI addition in the visual identity module. The golden pattern gives CLI installs, shared data and boot verification their own module. Base imports both under the existing branding enable condition. The install commands retain the original destinations and wrapper logic.

## Validation

```text
$ nix-instantiate --parse nix/modules/core/ouros-branding.nix >/dev/null && echo "BRANDING_NIX_OK"
BRANDING_NIX_OK
$ nix-instantiate --parse nix/modules/core/ouros-cli.nix >/dev/null && echo "CLI_NIX_OK"
CLI_NIX_OK
$ nix-instantiate --parse nix/modules/core/base.nix >/dev/null && echo "BASE_NIX_OK"
BASE_NIX_OK
$ nix eval --no-update-lock-file .#nixosConfigurations.ouros-vm.config.system.build.toplevel.drvPath
warning: Git tree '[redacted]' is dirty
"/nix/store/k1fdrc5p12yb46i9gx5jb7s9gqflms89-nixos-system-ouros-vm-26.11.20261220.1fbe61b.drv"
$ bash scripts/governance/tier0.d/check-sterility-leak-guard.sh --pre-commit
[tier0.d/check-sterility-leak-guard] PASS
$ git diff --cached --check
(no output)
```
