#!/usr/bin/env python3
"""Check Mission Control navigation and drawer wiring."""
from pathlib import Path
from html.parser import HTMLParser
import re
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[2]


class MissionControl(unittest.TestCase):
    def test_navigation(self):
        html = (ROOT / "dashboard.html").read_text()
        found = set()
        panels = []

        class Parser(HTMLParser):
            def handle_starttag(self, tag, attrs):
                attrs = dict(attrs)
                if "panel" in attrs.get("class", "").split():
                    panels.append(tag)
                if attrs.get("aria-label") == "Mission Control" or attrs.get("id") == "ouros-forensics-drawer":
                    self_test.assertFalse(panels)
                    found.add(tag)

            def handle_endtag(self, tag):
                if panels and panels[-1] == tag:
                    panels.pop()

        self_test = self
        Parser().feed(html)
        self.assertEqual(found, {"nav", "dialog"})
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
const tabs = ["topology","security","tools","queue"].map(ourosTab => ({dataset:{ourosTab}, setAttribute(key,value) { this[key] = value; }}));
const views = [], nodes = {};
let activeLens = "overview";
const setLens = id => { views.push(id); syncMissionTabs(id); };
const document = {
  getElementById: id => nodes[id] ??= {showModal() {}},
  querySelectorAll: () => tabs,
  addEventListener: (name, fn) => { if (name === "DOMContentLoaded") fn(); }
};
const setInterval = () => {};
const window = {_subscribeAgentState(fn) {
  for (const ts of ["2026-12-31", "2026-12-30", 1800000000, 1799999999000])
    fn({path:"agent_events[-1]", value:{ts}});
}};
""" + js[js.index("const lenses = { topology:"):js.index("function setLens(id")] + js[start:] + """
assert.deepEqual(views, []);
tabs.forEach(tab => {
  tab.onclick();
  assert.deepEqual(tabs.map(t => t["aria-pressed"]), tabs.map(t => String(t === tab)));
});
assert.deepEqual(views, ["overview","security","intelligence","operations"]);
nodes["ouros-open"].onclick();
assert.equal(JSON.parse(nodes["ouros-json"].textContent).ts, 1800000000);
"""], check=True)

    def test_drawer(self):
        js = (ROOT / "assets/dashboard.js").read_text()
        for handler in ('get("open").onclick', 'drawer.showModal()', 'get("close").onclick',
                        'drawer.close()', 'window._subscribeAgentState?.'):
            self.assertIn(handler, js)


if __name__ == "__main__":
    unittest.main()
