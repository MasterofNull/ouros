#!/usr/bin/env python3
"""Check Command Center card writers and the manual link without network access."""

from pathlib import Path

root = Path(__file__).resolve().parents[2]
html = (root / "dashboard.html").read_text()
js = (root / "assets/dashboard.js").read_text()
for obsolete in ("no backend route reports this yet", "no data source is wired to this value",
                 "AQ-OS CAPABILITY SURFACE"):
    assert obsolete.lower() not in html.lower(), obsolete

assert 'id="manualLink" href="http://127.0.0.1:8890"' in html
for card in ("decideEngineStatus", "decidePsiDrift", "decideCalibrationStatus", "histCurGates",
             "execGovernanceScore", "secHeroBadge", "secHeroGates", "opsHeroBadge",
             "opsHeroServices", "fleetHeroConsensus"):
    assert f'id="{card}"' in html, card
    assert f'setText("{card}",' in js, card

print("PASS: 10 card writers, manual link and OUROS branding")
