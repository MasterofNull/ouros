#!/usr/bin/env python3
"""Check Starter controls, dashboard JavaScript and the served root page."""

import re
import shutil
import subprocess
import sys
from html import unescape
from pathlib import Path

from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "dashboard/backend"))


def main() -> None:
    from api.main import app

    html = unescape((ROOT / "dashboard.html").read_text())
    assert 'data-ui-mode="operator"' in html
    assert 'id="uiMode"' in html and "Starter / Operator" in html
    assert re.search(r'html\[data-ui-mode="starter"\] #starterPanel\s*\{\s*display: grid !important;', html)
    for style in re.findall(r"<style[^>]*>(.*?)</style>", html, re.S):
        for selectors, declarations in re.findall(r"([^{}]+)\{([^{}]*)\}", style):
            if re.search(r"display\s*:\s*none\s*!important", declarations):
                assert "#starterPanel" not in map(str.strip, re.sub(r"\([^()]*\)", "", selectors).split(","))

    assert html.count(">_ Show Command/Nix") >= 2
    assert "<details>" in html and "<summary>" in html
    script = ROOT / "assets/dashboard.js"
    js = script.read_text()
    for token in ("ouros_ui_mode", "sessionStorage.getItem", "sessionStorage.setItem",
                  'modeButton.addEventListener("click"', "dataset.uiMode", "aria-pressed"):
        assert token in js, token
    if shutil.which("node"):
        subprocess.run(["node", "--check", str(script)], check=True)
    client = TestClient(app)
    try:
        response = client.get("/")
        assert response.status_code == 200, response.status_code
        assert 'id="uiMode"' in response.text
    finally:
        client.close()
    print("PASS dashboard starter mode")


if __name__ == "__main__":
    main()
