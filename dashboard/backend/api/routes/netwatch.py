"""Live egress snapshots."""

import asyncio
import copy
import json
import os
import shutil
import subprocess
import time

from fastapi import APIRouter

router = APIRouter()
_cache = {}


def _unavailable(reason):
    return {
        "schema_version": "ouros.netwatch.v1",
        "available": False,
        "activity_state": "UNAVAILABLE",
        "reason": reason,
        "flows": [],
        "anomalies": [],
        "summary": {"flows": 0, "anomalies": 0},
    }


def _snapshot(ebom):
    try:
        ttl = min(60.0, max(0.0, float(os.getenv("DASHBOARD_NETWATCH_TTL_SECONDS", "15"))))
    except ValueError:
        ttl = 15.0
    cached = _cache.get(ebom)
    if cached and time.monotonic() - cached[0] < ttl:
        return copy.deepcopy(cached[1])

    binary = os.getenv("OUROS_NETWATCH_BIN") or shutil.which("ouros-netwatch")
    if not binary:
        return _unavailable("ouros-netwatch not installed")
    command = [binary, "--live-proc", "--json"]
    if ebom:
        command.append("--ebom")
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=5.0, check=False)  # noqa: S603
        if result.returncode:
            return _unavailable("ouros-netwatch exited unsuccessfully")
        payload = json.loads(result.stdout)
        count = payload["summary"]["flows"]
        if type(count) is not int or count < 0:
            return _unavailable("invalid flow count")
        payload.update(available=True, activity_state="ACTIVE_TRAFFIC" if count else "IDLE_HEARTBEAT")
        snapshot = copy.deepcopy(payload)
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError, RecursionError):
        return _unavailable("ouros-netwatch execution or output failure")

    _cache[ebom] = (time.monotonic(), snapshot)
    return payload


@router.get("/security/egress")
async def egress():
    return await asyncio.to_thread(_snapshot, False)


@router.get("/security/egress/ebom")
async def egress_ebom():
    return await asyncio.to_thread(_snapshot, True)
