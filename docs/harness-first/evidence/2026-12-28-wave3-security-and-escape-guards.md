# Wave 3 security and escape guards

Firewall writes require the operator API key even on loopback. The tests simulate both firewall backends failing and exercise five unauthenticated requests through FastAPI. SSH checks inspect the VM declaration.

```sh
python3 -m py_compile dashboard/backend/api/routes/firewall.py scripts/system/ouros-review-escape scripts/testing/test-wave3-security-and-escapes.py
```

Exit 0. No output.

```sh
nix-instantiate --parse nix/hosts/ouros-vm/default.nix >/dev/null
```

Exit 0. No output.

```sh
python3 scripts/testing/test-wave3-security-and-escapes.py
```

Exit 0.

```text
....
----------------------------------------------------------------------
Ran 4 tests in 0.047s

OK
```
