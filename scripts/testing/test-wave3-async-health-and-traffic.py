#!/usr/bin/env python3
"""Exercise the actual health and traffic functions with isolated dependencies."""

import ast
import asyncio
import json
import os
import shutil
import subprocess
import threading
import time
import unittest
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from typing import Any
from unittest.mock import AsyncMock, Mock, patch


def load(path, names, **dependencies) -> dict[str, Any]:
    tree = ast.parse(Path(path).read_text())
    tree.body = [ast.parse("from __future__ import annotations").body[0]] + [node for node in tree.body if getattr(node, "name", None) in names]
    namespace = dict(asyncio=asyncio, datetime=datetime, timezone=timezone, os=os,
                     json=json, shutil=shutil, subprocess=subprocess, time=time, **dependencies)
    exec(compile(tree, path, "exec"), namespace)  # noqa: S102 - fixed repository functions only
    return namespace


class Health(unittest.IsolatedAsyncioTestCase):
    async def test_probes(self):
        pending = asyncio.Event()
        writer = Mock(wait_closed=AsyncMock())

        async def connect(host, port):
            await pending.wait()
            return None, writer

        started = set()
        ready = asyncio.Event()

        async def get(url):
            started.add(url)
            if len(started) == 5:
                ready.set()
            await ready.wait()
            if len(started) == 5 and url == next(iter(started)):
                raise OSError("offline")
            return SimpleNamespace(status_code=200, headers={})

        client = AsyncMock()
        client.__aenter__.return_value.get = get
        ops = load("ai-stack/mcp-servers/hybrid-coordinator/workflow/ops_handlers.py",
                   {"_probe_tcp", "handle_health_aggregate"},
                   web=SimpleNamespace(json_response=lambda body, status: body),
                   httpx=SimpleNamespace(AsyncClient=Mock(return_value=client)),
                   _config=SimpleNamespace(RALPH_WIGGUM_URL="ralph"), _HEALTH_HISTORY=[])
        with patch.object(asyncio, "open_connection", connect):
            task = asyncio.create_task(ops["_probe_tcp"]("host", 0))
            await asyncio.sleep(0)
            self.assertFalse(task.done())
            pending.set()
            await task
        writer.close.assert_called_once()
        writer.wait_closed.assert_awaited_once()
        result = await asyncio.wait_for(ops["handle_health_aggregate"](None), 2)
        self.assertEqual(result["status"], "degraded")
        self.assertEqual(len(result["servers"]), 5)


class Traffic(unittest.TestCase):
    def test_delta(self):
        route = load("dashboard/backend/api/routes/aistack.py",
                     {"_counter_advanced", "_collect_subsystem_traffic"},
                     _traffic_samples={}, _traffic_lock=threading.Lock(),
                     _MONITORED_SUBSYSTEMS=["auditd"])
        with patch.dict(os.environ, OUROS_NATS_MONITOR_URL=""), patch.object(subprocess, "run") as run, \
                patch.object(time, "monotonic", side_effect=range(0, 150, 30)):
            for cpu, expected in [(90, "IDLE_HEARTBEAT"), (90, "IDLE_HEARTBEAT"),
                                  (90.0165, "IDLE_HEARTBEAT"),
                                  (91.5165, "ACTIVE_TRAFFIC"), (91.5165, "IDLE_HEARTBEAT")]:
                run.return_value.stdout = f"ActiveState=active\nCPUUsageNSec={int(cpu * 1e9)}"
                row = route["_collect_subsystem_traffic"]()["subsystems"][0]
                self.assertEqual(row["traffic_state"], expected)


if __name__ == "__main__":
    unittest.main()
