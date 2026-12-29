#!/usr/bin/env python3
"""Check dashboard endpoint caching with a controlled monotonic clock."""

import asyncio
import copy
import sys
from pathlib import Path
from typing import Any
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "dashboard/backend"))
from api.routes import aistack


async def main() -> None:

    clock = 0
    calls = 0

    async def loader(days: int = 1) -> tuple[dict[str, Any], bool]:
        nonlocal calls
        calls += 1
        return {"rows": [calls]}, days != 0

    with patch.object(aistack, "time") as timer:
        timer.monotonic.side_effect = lambda: clock
        for name, ttl in (("proxy_hints_stats", 30), ("get_tool_execution_heatmap", 60),
                          ("get_training_health", 30)):
            endpoint = aistack._slow_endpoint_cache(ttl)(loader)
            first = await endpoint()
            expected = copy.deepcopy(first)
            first["rows"].clear()
            clock += ttl - 1
            assert await endpoint(days=1) == expected
            assert await endpoint(2) != expected
            clock += 1
            assert await endpoint() != expected
            assert await endpoint(0) != await endpoint(0)
            for days in range(3, 66):
                await endpoint(days)
            before = calls
            await endpoint(1)
            assert calls == before + 1
            print(name, "PASS")


if __name__ == "__main__":
    asyncio.run(main())
