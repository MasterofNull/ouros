#!/usr/bin/env python3
"""Regression checks for notification and alert history cards."""
from pathlib import Path
import runpy
import subprocess
import unittest
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[2]


class HistoryCards(unittest.TestCase):
    def test_notification_limits(self):
        tap = runpy.run_path(str(ROOT / "scripts/system/ouros-notification-tap"))
        parser = tap["NotifyStreamParser"]()
        parser.active = True
        parser.top_strings = ["Example", "", "T" * 512, "B" * 4096]
        item = parser._finalize()
        self.assertEqual(item["title"], "T" * 512)
        self.assertEqual(item["body"], "B" * 4096)
        self.assertTrue({"id", "ts", "source", "severity"} <= item.keys())

        telemetry = runpy.run_path(str(ROOT / "scripts/system/ouros-quickshell-telemetry"))
        load = telemetry["_load_notifications_state"]
        with TemporaryDirectory() as directory:
            state = Path(directory) / "history.json"
            self.assertTrue(tap["append_notification_item"](item, state))
            load.__globals__["NOTIFICATIONS_STATE_FILE"] = state
            saved = load()["items"][0]
            self.assertEqual(saved["title"], item["title"])
            self.assertEqual(saved["body"], item["body"])

    def test_hud(self):
        module = ROOT / "nix/home/base.nix"
        subprocess.run(["nix-instantiate", "--parse", module], stdout=subprocess.DEVNULL, check=True)
        source = module.read_text()
        card = source.split("component HistoryCard:", 1)[1].split("component HudPill:", 1)[0]
        for field in ("expandedNotifId", "expandedResolvedId"):
            self.assertIn('property string ' + field + ': ""', source)
            self.assertIn("notifMenu." + field + ' = expanded ? "" : itemId', card)
        for token in ("MouseArea", "Qt.PointingHandCursor", "onClicked: card.toggle()",
                      "activeFocusOnTab: true", "Keys.onReturnPressed: toggle()",
                      "Keys.onEnterPressed: toggle()", "Keys.onSpacePressed: toggle()", "Text.Wrap", "Text.ElideNone"):
            self.assertIn(token, card)
        self.assertIn('property string focusedCardId: ""', source)
        self.assertIn("if (activeFocus) notifMenu.focusedCardId = cardId", card)
        self.assertRegex(card, r'Component.onCompleted: \{\s*if \(notifMenu.focusedCardId === cardId && '
                               r'root.activeMenu === "notifications"\)\s*forceActiveFocus\(\)')
        for flag in ("true", "false"):
            self.assertIn("delegate: HistoryCard { resolved: " + flag + " }", source)

    def test_dashboard(self):
        path = ROOT / "assets/dashboard.js"
        subprocess.run(["node", "--check", path], check=True)
        source = path.read_text()
        helpers = source.split("function esc(v)", 1)[1].split("\n}", 1)[0]
        cards = source.split("function alertCard(", 1)[1].split("function _renderOverviewAlertBar", 1)[0]
        subprocess.run(["node", "-e", "function esc(v)" + helpers + "\n}\nfunction alertCard(" + cards + """
const assert = require("node:assert/strict");
const message = "<tag>" + "x".repeat(4096);
const html = alertCard({message}, "Alert", "ERR", "queue", "err");
assert.match(html, /tabindex="0" role="button" aria-expanded="false"/);
assert.ok(html.includes(esc(message)));
const button = {setAttribute(key, value) { this[key] = value; }};
const detail = {hidden: true};
const card = {contains: () => false, firstElementChild: button, lastElementChild: detail, dataset: {alertKey: "1"}};
const container = {querySelectorAll: () => [card]};
global.document = {};
global.window = {getSelection: () => null};
renderAlertCards(container, html);
card.onclick({target: {closest: () => null}});
assert.equal(button["aria-expanded"], "true");
assert.equal(detail.hidden, false);
for (const key of ["Enter", " "]) {
  button.onkeydown({key, preventDefault() {}});
  assert.equal(detail.hidden, key === "Enter");
  assert.equal(button["aria-expanded"], String(!detail.hidden));
}
renderAlertCards(container, html);
assert.equal(detail.hidden, false);
"""], check=True)


if __name__ == "__main__":
    unittest.main()
