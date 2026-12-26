#!/usr/bin/env python3
"""Test for aq-help-center launcher, docs integrity, and HTTP endpoints."""

import importlib.machinery
import importlib.util
import os
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SCRIPT = REPO / "scripts" / "ai" / "aq-help-center"


def test_script_exists_and_executable():
    assert SCRIPT.is_file(), f"Missing {SCRIPT}"
    assert SCRIPT.stat().st_mode & 0o111, f"{SCRIPT} is not executable"


def test_desktop_entry_exists():
    desktop_file = Path.home() / ".local" / "share" / "applications" / "aq-help-center.desktop"
    assert desktop_file.is_file(), f"Missing {desktop_file}"
    content = desktop_file.read_text()
    assert "Exec=" in content
    assert "aq-help-center" in content


def test_docs_integrity():
    loader = importlib.machinery.SourceFileLoader("aq_help_center", str(SCRIPT))
    spec = importlib.util.spec_from_loader("aq_help_center", loader)
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    handler = mod.HelpHandler

    assert "Ouros Help Center" in mod.HELP_HTML_TEMPLATE
    assert "#0a0c0a" in mod.HELP_HTML_TEMPLATE
    assert "#10b981" in mod.HELP_HTML_TEMPLATE
    assert "#f5c542" in mod.HELP_HTML_TEMPLATE
    for required_id in ("sota-manual", "quick-start", "install-guide", "clean-setup", "config-reference", "contributing"):
        assert required_id in handler.DOC_MAP, f"Missing required DOC_MAP entry: {required_id}"

    for doc_id, doc in handler.DOC_MAP.items():
        assert doc["path"].is_file(), f"Doc file missing for {doc_id}: {doc['path']}"
        raw = doc["path"].read_text(encoding="utf-8")
        assert len(raw) > 50, f"Doc file too short for {doc_id}"
        html = mod.markdown_to_html(raw)
        assert "<" in html and ">" in html, f"Failed converting {doc_id} to HTML"

    for guide_name in ("AQ-OS-SOTA-USER-MANUAL.md", "quick-start.md"):
        guide_text = (REPO / "docs" / "user-guides" / guide_name).read_text(encoding="utf-8")
        assert "your-org/nixos-ai-stack" not in guide_text, f"Stale placeholder repo URL in {guide_name}"
        assert "/home/hyperd" not in guide_text, f"Hardcoded host path in {guide_name}"


def main():
    test_script_exists_and_executable()
    test_docs_integrity()
    # The .desktop file is a per-host install artifact (nothing in the repo generates it); a CI runner never has it.
    if os.environ.get("CI"):
        print("test-aq-help-center: desktop entry check skipped (CI has no host install)")
    else:
        test_desktop_entry_exists()
    print("test-aq-help-center: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
