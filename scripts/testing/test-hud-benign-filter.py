#!/usr/bin/env python3
"""Check source and message boundaries for both HUD filters."""

import json
import runpy
import tempfile
import unittest
from pathlib import Path

SYSTEM = Path(__file__).resolve().parents[1] / "system"


class HudFilterTest(unittest.TestCase):
    def test_stored_journal_notifications(self):
        load = runpy.run_path(str(SYSTEM / "ouros-quickshell-telemetry"))["_load_notifications_state"]
        watcher = "Failed to create watcher for com.system76.Cosmic"
        messages = [
            ("systemd", "aq-confine-cgmem000001.scope: Failed with result 'oom-kill'."),
            ("cosmic-session", watcher),
            ("cosmic-launcher", watcher),
            ("cosmic-session", "No schemas installed"),
            ("cosmic-launcher", "Received an event for non-existent source"),
            ("systemd", "database.service: Failed with result 'oom-kill'."),
            ("sudo", "user : authentication failure"),
        ]
        with tempfile.TemporaryDirectory() as directory:
            state = Path(directory) / "notifications.json"
            load.__globals__["NOTIFICATIONS_STATE_FILE"] = state
            for prefix in ("jnl:", "sysjnl:"):
                with self.subTest(prefix=prefix):
                    items = [
                        dict(id=f"{prefix}{index}", source=source, title=source, body=body)
                        for index, (source, body) in enumerate(messages)
                    ]
                    state.write_text(json.dumps({"items": items}), encoding="utf-8")
                    self.assertEqual([item["id"] for item in load()["items"]], [prefix + "5", prefix + "6"])

    def test_attention_history(self):
        read = runpy.run_path(str(SYSTEM / "ouros-quickshell-telemetry"))["_read_notifications"]
        with tempfile.TemporaryDirectory() as directory:
            history = Path(directory) / "history.json"
            queue = Path(directory) / "ATTENTION.json"
            read.__globals__.update(
                NOTIFICATIONS_STATE_FILE=history,
                ATTENTION_MIRROR_FILE=Path(directory) / "mirror.json",
                _attention_queue_candidates=lambda: [queue],
                _collect_journal_notifications=list,
                _collect_system_journal_notifications=list,
                _collect_resolved_alerts=list,
            )
            ids = ["attn:pending", "attn:resolved"]
            history.write_text(json.dumps({"items": [{"id": nid} for nid in ids]}))
            for content, expected in [
                (None, ids),
                ("invalid", ids),
                (json.dumps({"alerts": [{"id": "pending", "status": "pending"}]}), ids[:1]),
                ('{"alerts":[]}', []),
            ]:
                with self.subTest(content=content):
                    if content is not None:
                        queue.write_text(content)
                    read()
                    items = json.loads(history.read_text())["items"]
                    self.assertEqual([item["id"] for item in items], expected)

    def test_filters(self):
        scope = "aq-confine-cgmem000001.scope: Failed with result 'oom-kill'."
        warning = "[2026-12-27T04:44:14Z WARN  gilrs::gamepad] No mapping found for UUID 03000000-b036"
        cases = (
            ("systemd", scope, True),
            ("systemd", "llama-cpp.service: Failed with result 'oom-kill'.", False),
            ("systemd", scope.replace("000001", "xyz"), False),
            ("systemd", scope.replace("oom-kill", "timeout"), False),
            ("cosmic-session", warning, True),
            ("cosmic-session", "Default mapping will be used.", True),
            ("cosmic-session", "  Default mapping will be used ", True),
            ("cosmic-session", "Fatal compositor crash", False),
            ("cosmic-session", "Default mapping will be used. Fatal error", False),
            ("cosmic-session", scope, False),
            ("systemd", warning, False),
            ("systemd", "Default mapping will be used.", False),
        )
        for script, function in (
            ("ouros-quickshell-telemetry", "_is_benign_journal_notification"),
            ("ouros-notification-tap", "is_benign_notification"),
        ):
            predicate = runpy.run_path(str(SYSTEM / script))[function]
            for source, message, expected in cases:
                with self.subTest(script=script, source=source, message=message):
                    self.assertIs(predicate(source, message), expected)


if __name__ == "__main__":
    unittest.main()
