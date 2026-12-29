#!/usr/bin/env python3
"""Check Command Center card writers and the manual link without network access."""

from pathlib import Path

root = Path(__file__).resolve().parents[2]
html = (root / "dashboard.html").read_text()
js = (root / "assets/dashboard.js").read_text()
for obsolete in ("no backend route reports this yet", "no data source is wired to this value",
                 "AQ-OS CAPABILITY SURFACE"):
    assert obsolete.lower() not in html.lower(), obsolete

assert 'id="manualLink" href="#manual" data-help-port="8890"' in html
assert "http://127.0.0.1:" not in html
assert "manualLink.dataset.helpPort" in js
assert "manualLink.href = `${window.location.protocol}//${window.location.hostname}:${port}`" in js
assert "loadSecCompliance()" in js.split("async function refreshAll()", 1)[1].split("DOMContentLoaded", 1)[0]
for card in ("decideEngineStatus", "histCurGates",
             "execGovernanceScore", "secHeroBadge", "secHeroGates", "opsHeroBadge",
             "opsHeroServices", "fleetHeroConsensus"):
    assert f'id="{card}"' in html, card
    assert f'setText("{card}",' in js, card

print("PASS: 8 card writers, manual link and OUROS branding")
