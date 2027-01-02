#!/usr/bin/env python3
"""Check dashboard health expiry, PM projection sharing and service ordering."""

import asyncio
import sys
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "dashboard/backend"))
from api.routes import health, pm


class Warmup(unittest.IsolatedAsyncioTestCase):
    async def test_health(self):
        with patch.object(health, "_load_persisted_qa_results", return_value=None), \
                patch.object(health, "_run_aq_qa_layered", new_callable=AsyncMock) as run:
            self.assertEqual(health._LAYERED_FAILURE_CACHE_TTL, 120.0)
            for failed, ttl in [(0, health._LAYERED_CACHE_TTL), (1, 120.0)]:
                run.return_value = {"failed": failed, "layers": {"1": [{"status": "FAIL"}]}}
                await health._run_aq_qa_layered_background()
                self.assertAlmostEqual(health._layered_cache["expires_at"] - health.time.monotonic(), ttl, delta=1)
            health._layered_cache["expires_at"] = health.time.monotonic()
            for enabled in (False, True):
                with patch.object(health, "_LAYERED_BACKGROUND_ENABLED", enabled):
                    result = await health.get_layered_health()
                    self.assertEqual(result["failed"], 1)
                    self.assertEqual(result["layers"], run.return_value["layers"])
                    self.assertFalse(result["pending"])
                    self.assertEqual(result["refreshing"], enabled)
                    await asyncio.sleep(0)
                    self.assertEqual(run.await_count, 2 + enabled)

    async def test_progress(self):
        pm._invalidate_progress_cache()
        with patch.object(pm, "_compute_progress_fingerprint", return_value="a") as fingerprint, \
                patch.object(pm, "_project_progress", new_callable=AsyncMock) as project:
            async def projection():
                await asyncio.sleep(0)
                return {"dev_tracker": {}}

            project.side_effect = projection
            await asyncio.gather(*(pm.get_pm_progress() for _ in range(8)))
            self.assertEqual(project.await_count, 1)
            fingerprint.return_value = "b"
            await pm.get_pm_progress()
            self.assertEqual(project.await_count, 2)
            await pm.get_pm_progress(refresh=1)
            self.assertEqual(project.await_count, 3)

    def test_ordering(self):
        module = (ROOT / "nix/modules/services/command-center-dashboard.nix").read_text()
        service = module.split("systemd.services.command-center-dashboard-api =")[1]
        self.assertIn('"ai-hybrid-coordinator.service"', service.split("after =")[1].split(";")[0])


if __name__ == "__main__":
    unittest.main()
