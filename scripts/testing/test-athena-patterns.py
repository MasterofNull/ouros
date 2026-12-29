#!/usr/bin/env python3
"""Unified verification suite for Athena patterns (A1 source trust, A2 topic drift, A3 dual budget)."""
from __future__ import annotations

import asyncio
import os
import subprocess
import sys
import textwrap
import time
import unittest
import urllib.error
import urllib.request
from collections import Counter
from pathlib import Path
from types import SimpleNamespace
from typing import Any
from unittest.mock import AsyncMock, patch

REPO_ROOT = Path(__file__).resolve().parents[2]


class TestAthenaPatterns(unittest.TestCase):
    def _run_suite(self, rel_path: str) -> None:
        res = subprocess.run(
            [sys.executable, str(REPO_ROOT / rel_path)],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(res.returncode, 0, f"{rel_path} failed:\n{res.stdout}\n{res.stderr}")

    def test_a1_source_trust(self) -> None:
        self._run_suite("scripts/testing/test-source-trust.py")

    def test_a2_topic_drift(self) -> None:
        self._run_suite("scripts/testing/test-topic-drift.py")

    def test_a3_dual_budget(self) -> None:
        self._run_suite("scripts/testing/test-agent-budget-phase.py")

    def test_wired_callers_present(self) -> None:
        route_handler = (REPO_ROOT / "ai-stack/mcp-servers/hybrid-coordinator/core/route_handler.py").read_text(encoding="utf-8")
        http_impl = (REPO_ROOT / "ai-stack/mcp-servers/hybrid-coordinator/http_server_impl.py").read_text(encoding="utf-8")
        agent_exec = (REPO_ROOT / "ai-stack/local-agents/agent_executor.py").read_text(encoding="utf-8")
        self.assertIn("source_trust", route_handler)
        self.assertIn("topic_drift", http_impl)
        self.assertIn("budget_phase", agent_exec)

    def test_budget_transitions_and_kill_switch(self) -> None:
        executor = REPO_ROOT / "ai-stack/local-agents/agent_executor.py"
        source = executor.read_text(encoding="utf-8")
        start = source.index("            if not _budget_signal_disabled:")
        end = source.index("\n            try:", start)
        branch = textwrap.indent(textwrap.dedent(source[start:end]), "        ")
        namespace: dict[str, Any] = {
            "_AI_LIB_PATH": str(REPO_ROOT / "scripts/ai/lib"), "sys": sys, "Path": Path, "os": os, "time": time, "Counter": Counter,
            "task": SimpleNamespace(id="test"), "_watchdog_last_activity": 0,
            "_HARD_TOOL_CALL_CEILING": 100, "_HARD_WALL_BUDGET_S": 3600,
            "_estimate_prompt_tokens": lambda messages: 1,
        }
        exec("async def run(self):\n"  # noqa: S102 - local executor branch only
             "    _budget_phase = 'ok'\n"
             "    agent_budget_phase_counts = Counter()\n"
             "    _budget_signal_disabled = _budget_hard_reached = False\n"
             "    _loop_start = time.time()\n"
             "    messages = [{'role': 'user', 'content': 'test'}]\n"
             "    for tool_call_count in (80, 81, 95, 96):\n"
             "        _call_messages = messages\n"
             + branch + "\n    return _budget_hard_reached, _call_messages != messages", namespace)
        sys.path.insert(0, str(REPO_ROOT / "scripts/ai/lib"))
        self.addCleanup(sys.path.pop, 0)
        import context_boundary
        config = context_boundary.load_budget_config()
        for enabled in (True, False):
            emit = AsyncMock()
            with patch("context_boundary.load_budget_config", return_value={**config, "enabled": enabled}):
                result = asyncio.run(namespace["run"](SimpleNamespace(_emit_agent_event=emit)))
            self.assertEqual(result, (enabled, enabled))
            events = [(call.args[1], call.args[2]["phase"], call.args[2]["transition_count"])
                      for call in emit.await_args_list]
            self.assertEqual(events, [("agent_budget_phase", "soft", 1),
                                      ("agent_budget_phase", "hard", 1)] if enabled else [])

    def test_a4_metrics_and_budget_phase_live_wiring(self) -> None:
        metrics_py = (REPO_ROOT / "ai-stack/mcp-servers/hybrid-coordinator/core/metrics.py").read_text(encoding="utf-8")
        http_impl = (REPO_ROOT / "ai-stack/mcp-servers/hybrid-coordinator/http_server_impl.py").read_text(encoding="utf-8")
        agent_exec = (REPO_ROOT / "ai-stack/local-agents/agent_executor.py").read_text(encoding="utf-8")

        self.assertIn("TOPIC_DRIFT_EVENTS", metrics_py)
        self.assertIn("hybrid_topic_drift_events_total", metrics_py)
        self.assertIn("hybrid_source_trust_results_total", metrics_py)
        self.assertIn("TOPIC_DRIFT_EVENTS", http_impl)
        self.assertIn("agent_budget_phase", agent_exec)
        self.assertIn("compute_budget_phase", agent_exec)

        # When hybrid-coordinator is live on loopback, assert the Prometheus metrics are exported.
        try:
            with urllib.request.urlopen("http://127.0.0.1:8003/metrics", timeout=1.5) as resp:
                if resp.status == 200:
                    body = resp.read().decode("utf-8", errors="replace")
                    self.assertIn("hybrid_topic_drift_events_total", body)
                    self.assertIn("hybrid_source_trust_results_total", body)
        except (OSError, urllib.error.URLError):
            pass


if __name__ == "__main__":
    unittest.main()
