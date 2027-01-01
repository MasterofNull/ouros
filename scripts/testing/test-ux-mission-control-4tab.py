#!/usr/bin/env python3
"""Check Mission Control navigation and drawer wiring."""
from pathlib import Path
import re
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[2]


class MissionControl(unittest.TestCase):
    def test_navigation(self):
        html = (ROOT / "dashboard.html").read_text()
        self.assertEqual(re.findall(r'data-ouros-tab="([^"]+)"[^>]*>([^<]+)', html), [
            ("topology", "Mission Control"),
            ("security", "Security &amp; Privacy"),
            ("tools", "Tools &amp; Telemetry"),
            ("queue", "Queue &amp; Approvals"),
        ])
        for name in ("section-agent-outcomes", "section-mission-control", "ouros-forensics-drawer"):
            self.assertEqual(html.count(f'id="{name}"'), 1)

    def test_behavior(self):
        js = (ROOT / "assets/dashboard.js").read_text()
        start = js.rindex('  const get = id => document.getElementById("ouros-"')
        start = js.rindex("document.addEventListener", 0, start)
        subprocess.run(["node", "-e", """
const assert = require("node:assert/strict");
const tabs = ["topology","security","tools","queue"].map(ourosTab => ({dataset:{ourosTab}}));
const views = [], nodes = {};
const setLens = id => views.push(id);
const document = {
  getElementById: id => nodes[id] ??= {showModal() {}},
  querySelectorAll: () => tabs,
  addEventListener: (name, fn) => { if (name === "DOMContentLoaded") fn(); }
};
const setInterval = () => {};
const window = {_subscribeAgentState(fn) {
  for (const ts of ["2026-12-31", "2026-12-30"])
    fn({path:"agent_events[-1]", value:{ts}});
}};
""" + js[start:] + """
assert.deepEqual(views, []);
tabs.forEach(tab => tab.onclick());
assert.deepEqual(views, ["overview","security","intelligence","operations"]);
nodes["ouros-open"].onclick();
assert.equal(JSON.parse(nodes["ouros-json"].textContent).ts, "2026-12-31");
"""], check=True)

    def test_drawer(self):
        js = (ROOT / "assets/dashboard.js").read_text()
        for handler in ('get("open").onclick', 'drawer.showModal()', 'get("close").onclick',
                        'drawer.close()', 'window._subscribeAgentState?.'):
            self.assertIn(handler, js)


if __name__ == "__main__":
    unittest.main()
