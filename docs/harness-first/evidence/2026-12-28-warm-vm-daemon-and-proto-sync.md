# Warm VM and proto sync

VM tests used dry runs and mocks. Git tests used temporary local repositories. Live QEMU and guest sudo remain unverified.

```text
$ python3 -m py_compile scripts/system/ouros-vm scripts/system/ouros-proto-sync scripts/testing/test-ouros-vm.py scripts/testing/test-ouros-proto-sync.py
exit 0
$ python3 scripts/testing/test-ouros-vm.py
.................
----------------------------------------------------------------------
Ran 17 tests in 0.199s

OK
exit 0
$ python3 scripts/testing/test-ouros-proto-sync.py
....
----------------------------------------------------------------------
Ran 4 tests in 0.815s

OK
exit 0
$ ruff check scripts/system/ouros-vm scripts/system/ouros-proto-sync scripts/testing/test-ouros-vm.py scripts/testing/test-ouros-proto-sync.py
All checks passed!
exit 0
```
