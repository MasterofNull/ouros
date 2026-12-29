#!/usr/bin/env python3
"""Exercise the Security card with local DOM and API fixtures."""

import subprocess
from pathlib import Path


def main() -> None:
    root = Path(__file__).resolve().parents[2]
    html = (root / "dashboard.html").read_text().split('id="panel-security"', 1)[1]
    js = (root / "assets/dashboard.js").read_text()
    for name in ("EgressCard", "ActivityBadge", "FlowCount", "AnomalyCount",
                 "Sources", "AnomalyList", "EbomBtn", "DownloadStatus"):
        assert html.count(f'id="netwatch{name}"') == 1
    assert 'addEventListener("click", downloadNetwatchEbom)' in js
    assert "loadNetwatchEgress()," in js.split("async function loadSecurity()", 1)[1]
    code = js[js.index("const escapeHtml ="):js.index("async function loadActiveDefense()")]
    subprocess.run(["node", "-e", code + """
const assert = require("node:assert/strict");
const nodes = {};
const document = {
  getElementById: id => nodes[id] ??= {},
  createElement: () => ({click() { assert.equal(this.download, "ouros-egress-ebom.json"); }})
};
const setText = (id, value) => document.getElementById(id).textContent = value;
let data = {activity:"ACTIVE_TRAFFIC", flow_count:0, active_sources:["dns"],
  anomalies:[{severity:"HIGH", message:"<img>"}, {severity:"MEDIUM", message:"test"}]};
const apiFetch = path => {
  assert.ok(["/security/egress", "/security/egress/ebom"].includes(path));
  return data;
};
(async () => {
  await loadNetwatchEgress();
  assert.equal(nodes.netwatchFlowCount.textContent, 0);
  assert.match(nodes.netwatchAnomalyList.innerHTML, /&lt;img&gt;.*MEDIUM/);
  data = {activity:"IDLE_HEARTBEAT", anomalies:[]};
  await loadNetwatchEgress();
  assert.match(nodes.netwatchAnomalyList.innerHTML, /No HIGH/);
  await downloadNetwatchEbom({currentTarget:{}});
  assert.equal(nodes.netwatchDownloadStatus.textContent, "");
  data = null;
  await loadNetwatchEgress();
  assert.equal(nodes.netwatchActivityBadge.textContent, "UNAVAILABLE");
  assert.equal(nodes.netwatchFlowCount.textContent, "--");
})().catch(error => { console.error(error); process.exitCode = 1; });
"""], check=True)


if __name__ == "__main__":
    main()
