#!/usr/bin/env python3
"""Check dashboard endpoint caching with a controlled monotonic clock."""

import asyncio
import os
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "dashboard/backend"))
from api.routes import aistack


async def main() -> None:
    ttls = [float(os.getenv("DASHBOARD_" + name + "_TTL_SECONDS", default)) for name, default in (
        ("HINTS_STATS", "30"), ("TOOLS_HEATMAP", "60"), ("TRAINING_HEALTH", "30"),
    )]
    for route, ttl in zip((
        aistack.proxy_hints_stats,
        aistack.get_tool_execution_heatmap,
        aistack.get_training_health,
    ), ttls, strict=True):
        aistack.clear_slow_endpoint_caches()
        clock = SimpleNamespace(monotonic=lambda: 100.0)
        with (
            patch.object(aistack, "time", clock),
            patch.object(aistack, "_hybrid_dual_auth_headers", return_value={}),
            patch.object(aistack, "fetch_with_fallback", return_value={"available": True}) as fetch,
            patch.object(aistack, "Path") as path,
            patch.object(aistack, "_FINETUNE_DATASET_PATH") as dataset,
        ):
            dataset.exists.return_value = False
            audit = path.return_value
            audit.exists.return_value = True
            audit.read_text.return_value = ""
            upstream = audit.read_text if route is aistack.get_tool_execution_heatmap else fetch
            first = await route()
            assert await route() == first
            assert upstream.call_count == 1, route
            clock.monotonic = lambda ttl=ttl: 100.0 + ttl
            await route()
            assert upstream.call_count == 2, route
            aistack.clear_slow_endpoint_caches()
            await route()
            assert upstream.call_count == 3, route
            aistack.clear_slow_endpoint_caches()
            fetch.return_value = {"available": False}
            audit.read_text.side_effect = OSError("audit unavailable")
            await route()
            await route()
            assert upstream.call_count == 5, route


if __name__ == "__main__":
    asyncio.run(main())
