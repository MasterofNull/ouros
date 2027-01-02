#!/usr/bin/env python3
"""Check shared Ouros assets and both center entrypoints."""
from io import BytesIO
import runpy
import subprocess
from unittest.mock import Mock
from pathlib import Path
import re

css = Path("assets/ouros-tokens.css").read_text()
js = Path("assets/ouros-command-palette.js").read_text()
for state in ("ok", "warn", "crit", "local"):
    assert f"--ouros-{state}: oklch(" in css
print("PASS OKLCH tokens")
assert "event.ctrlKey || event.metaKey" in js and 'toLowerCase() !== "k"' in js
assert not re.search(r"//|fetch|sendBeacon|telemetry|analytics|sentry|posthog|XMLHttpRequest", js, re.I)
print("PASS Ctrl+K and Cmd+K without external calls")
for path in ("dashboard.html", "scripts/ai/aq-help-center"):
    html = Path(path).read_text()
    assert 'href="/assets/ouros-tokens.css"' in html
    assert 'src="/assets/ouros-command-palette.js"' in html
    print("PASS shared assets in", path)

handler = runpy.run_path("scripts/ai/aq-help-center")["HelpHandler"]
for name, mime in (("ouros-tokens.css", "text/css"), ("ouros-command-palette.js", "text/javascript")):
    request = Mock(path="/assets/" + name, command="GET", wfile=BytesIO())
    handler.do_GET(request)
    request.send_response.assert_called_once_with(200)
    request.send_header.assert_any_call("Content-Type", mime)
    assert request.wfile.getvalue() == Path("assets", name).read_bytes()
print("PASS Help Center asset routes")

dashboard = Path("assets/dashboard.js").read_text()
hotkeys = dashboard.split("// Global hotkeys for operator cockpit", 1)[1].split("});", 1)[0]
subprocess.run(["node"], text=True, check=True, input="""
const assert = require("node:assert/strict");
let listener, calls = 0, open = "dialog[open]", drawer = false, focus = "button";
const document = {
  getElementById: id => id === "ouros-forensics-drawer" ? {open: drawer} : null,
  activeElement: {closest: selector => selector.split(",").includes(focus)},
  addEventListener: (_, callback) => listener = callback,
  querySelector: selector => open && selector.includes(open)
};
const toggleGlobalPauseUI = () => calls++;
const quickApproveUI = toggleGlobalPauseUI;
const steerAgentUI = toggleGlobalPauseUI;
""" + hotkeys + """});
for (open of ["dialog[open]", "[role=dialog]:not([hidden]):not([aria-hidden=true])", ".ouros-cmd-palette[open]"]) {
  for (const key of ["Space", "a", "s"]) {
    listener({key, code: key, preventDefault() {}});
  }
}
open = false;
listener({code: "Space", preventDefault() {}});
drawer = true;
listener({key: "a"});
drawer = false;
focus = "input";
for (const key of ["Space", "a", "s"]) {
  listener({key, code: key, preventDefault() {}});
}
assert.equal(calls, 0);
focus = "button";
listener({key: "a"});
delete document.getElementById;
document.activeElement = {};
listener({key: "s"});
assert.equal(calls, 2);

""")
assert "dialog.onkeydown = event => {\n    event.stopPropagation();" in js
print("PASS dialog hotkey isolation")
