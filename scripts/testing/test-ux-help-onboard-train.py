#!/usr/bin/env python3
"""Verify the local Help Center onboarding page."""
from pathlib import Path
import re
import runpy

page = runpy.run_path(str(Path(__file__).resolve().parents[1] / "ai/aq-help-center"))["HELP_HTML_TEMPLATE"]
for item in ("Quick Start &amp; Onboarding", "CLI &amp; Tools Reference",
             "Training &amp; Security Guides", "event.key === '/'", "query.focus()",
             "Model Onboarding", "Model Manager", "/v1/models", "tabular-nums"):
    assert item in page, item
assert page.count('type="checkbox"') == 3
assert not re.search(r'(?i)https?://(?!127[.]0[.]0[.]1:)|telemetry|<script[^>]+src=', page)
print("PASS Help Center navigation, search, onboarding and local assets")
