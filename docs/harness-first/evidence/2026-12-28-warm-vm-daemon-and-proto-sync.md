# Warm VM and proto sync

VM tests used dry runs and mocks. Git tests used temporary local repositories. Live QEMU and guest sudo remain unverified. The warm launcher keeps `.ouros-vm-authorized-key` in the worktree while the warm VM is running (because the guest reads it on every SSH authentication) and removes it on `ouros-vm stop` or on failed/interrupted `start`. While a warm VM is running on a worktree, concurrent `ouros-vm verify` or `dev` runs on that same worktree fail closed with `FileExistsError` until `ouros-vm stop` clears the key file.

```text
$ env XDG_CACHE_HOME=/tmp/ouros-vm-eval-y60i05 nix eval --no-update-lock-file --raw .#nixosConfigurations.ouros-vm-ai-dev.config.virtualisation.vmVariant.system.build.toplevel.outPath
/nix/store/i3p32awgb4rcaipsfbvabmnk4zip6cmy-nixos-system-ouros-vm-26.11.20261220.1fbe61b
exit 0
$ python3 -m py_compile scripts/system/ouros-vm scripts/testing/test-ouros-vm.py
exit 0
$ python3 scripts/testing/test-ouros-vm.py
.....................
----------------------------------------------------------------------
Ran 21 tests in 0.248s

OK
exit 0
$ python3 scripts/testing/test-ouros-proto-sync.py
....
----------------------------------------------------------------------
Ran 4 tests in 0.940s

OK
exit 0
$ ruff check scripts/system/ouros-vm scripts/testing/test-ouros-vm.py
All checks passed!
exit 0
```

## VM key lifecycle and branch guard

```text
$ python3 -m py_compile scripts/system/ouros-vm scripts/system/ouros-proto-sync scripts/testing/test-ouros-vm.py scripts/testing/test-ouros-proto-sync.py
$ ruff check scripts/system/ouros-vm scripts/system/ouros-proto-sync scripts/testing/test-ouros-vm.py scripts/testing/test-ouros-proto-sync.py
All checks passed!
$ python3 scripts/testing/test-ouros-vm.py
......................
----------------------------------------------------------------------
Ran 22 tests in 0.273s

OK
$ python3 scripts/testing/test-ouros-proto-sync.py
.....
----------------------------------------------------------------------
Ran 5 tests in 1.252s

OK
```
