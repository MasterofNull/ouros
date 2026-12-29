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
$ python3 scripts/testing/test-wave3-security-and-escapes.py
.....
----------------------------------------------------------------------
Ran 5 tests in 0.134s

OK
Exit 0
$ python3 scripts/testing/test-dashboard-runtime-controls.py
2026-12-28 11:06:15,148 - api.main - INFO - Assets directory mounted from /home/hyperd/Documents/ouros/.agents/delegation/worktrees/codex-20261228-110421-3k67we/assets
2026-12-28 11:06:15,158 - api.main - INFO - Assets directory mounted from /home/hyperd/Documents/ouros/.agents/delegation/worktrees/codex-20261228-110421-3k67we/assets
2026-12-28 11:06:15,214 - api.main - INFO - Starting NixOS Dashboard API...
2026-12-28 11:06:15,215 - api.main - INFO - Dashboard API started successfully
2026-12-28 11:06:16,080 - httpx2 - INFO - HTTP Request: GET http://testserver/api/health "HTTP/1.1 200 OK"
2026-12-28 11:06:16,088 - httpx2 - INFO - HTTP Request: GET http://testserver/api/health "HTTP/1.1 200 OK"
2026-12-28 11:06:16,091 - httpx2 - INFO - HTTP Request: GET http://testserver/api/health "HTTP/1.1 429 Too Many Requests"
2026-12-28 11:06:16,098 - api.services.context_store - INFO - Started tracking deployment: audit-test
2026-12-28 11:06:16,098 - api.routes.deployments - INFO - Started tracking deployment: audit-test
2026-12-28 11:06:16,101 - httpx2 - INFO - HTTP Request: POST http://testserver/api/deployments/start?deployment_id=audit-test&command=deploy+test&user=codex "HTTP/1.1 200 OK"
2026-12-28 11:06:16,108 - httpx2 - INFO - HTTP Request: GET http://testserver/api/audit/operator/summary "HTTP/1.1 200 OK"
2026-12-28 11:06:16,116 - httpx2 - INFO - HTTP Request: GET http://testserver/api/audit/operator/events?limit=10 "HTTP/1.1 200 OK"
2026-12-28 11:06:16,123 - httpx2 - INFO - HTTP Request: GET http://testserver/api/audit/operator/integrity?limit=10 "HTTP/1.1 200 OK"
2026-12-28 11:06:16,130 - httpx2 - INFO - HTTP Request: GET http://testserver/api/audit/operator/integrity?limit=1 "HTTP/1.1 200 OK"
2026-12-28 11:06:16,137 - httpx2 - INFO - HTTP Request: GET http://testserver/api/audit/operator/events?limit=10&path_prefix=%2Fapi%2Fdeployments&method=POST&category=operator_write "HTTP/1.1 200 OK"
2026-12-28 11:06:16,151 - httpx2 - INFO - HTTP Request: POST http://testserver/api/firewall/captive-portal/enable "HTTP/1.1 403 Forbidden"
2026-12-28 11:06:16,159 - httpx2 - INFO - HTTP Request: POST http://testserver/api/firewall/captive-portal/disable "HTTP/1.1 403 Forbidden"
2026-12-28 11:06:16,166 - api.routes.firewall - INFO - Firewall audit: captive_portal_enable success=True ip=testclient
2026-12-28 11:06:16,166 - api.routes.firewall - INFO - Captive portal bypass enabled for 3m by testclient
2026-12-28 11:06:16,168 - httpx2 - INFO - HTTP Request: POST http://testserver/api/firewall/captive-portal/enable "HTTP/1.1 200 OK"
2026-12-28 11:06:16,174 - httpx2 - INFO - HTTP Request: GET http://testserver/api/firewall/captive-portal/status "HTTP/1.1 200 OK"
2026-12-28 11:06:16,179 - api.routes.firewall - INFO - Firewall audit: captive_portal_disable success=True ip=testclient
2026-12-28 11:06:16,181 - httpx2 - INFO - HTTP Request: POST http://testserver/api/firewall/captive-portal/disable "HTTP/1.1 200 OK"
2026-12-28 11:06:16,184 - api.main - INFO - Shutting down Dashboard API...
PASS: dashboard runtime controls regression
Exit 0
$ bash -n lib/l1-infra/deploy/commands/security.sh
Exit 0
$ node --check assets/dashboard.js
Exit 0
$ python3 scripts/governance/check-python-types.py --staged
PASS: python type/lint gate, 3 files, {'basedpyright': 2, 'ruff': 39} within baseline
Exit 0
```
