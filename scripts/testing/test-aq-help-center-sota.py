#!/usr/bin/env python3
"""Hermetic HTTP tests for Diataxis discovery, /api/search, HEAD, /health, and CLI catalog."""
import http.client
import json
import re
import runpy
import shutil
import subprocess
import tempfile
import threading
import unittest
from http.server import HTTPServer
from pathlib import Path
from typing import Any


def main() -> None:
    script = Path(__file__).resolve().parents[1] / "ai" / "aq-help-center"
    module = runpy.run_path(str(script))
    handler = module["HelpHandler"]
    assert module["discover_docs"]()["workflow-canon"]["category"] == "explanation"
    render = module["markdown_to_html"]
    code = render("```\n&<>\n```")
    assert "&amp;&lt;&gt;" in code and "&amp;amp;" not in code
    assert "<blockquote>quote</blockquote>" in render("> quote")
    assert "href=" not in render("[bad](javascript:alert(1)) [bad](data:text/html,x)")
    assert 'href="/a&quot;b"' in render('[safe](/a"b)')
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        handler.do_GET.__globals__.update(REPO_ROOT=root, DOCS_DIR=root / "docs")
        handler.DOC_MAP = {"sota-manual": {"title": "Manual", "path": root / "manual.md"}}
        (root / "manual.md").write_text("needle " * 50)
        for folder in ("architecture", "operations", "security", "user-guides"):
            path = root / "docs" / folder
            path.mkdir(parents=True)
            (path / "guide.md").write_text("# Needle Guide\nBody text")
        cli = root / "scripts/ouros-demo"
        cli.parent.mkdir()
        cli.write_text("#!/bin/sh\n# Demo summary\n")
        cli.chmod(0o755)
        with HTTPServer(("127.0.0.1", 0), handler) as server:
            thread = threading.Thread(target=server.serve_forever)
            thread.start()
            connection = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=5)

            def request(path: str, method: str = "GET") -> Any:
                connection.request(method, path)
                response = connection.getresponse()
                assert response.status == 200 and response.getheader("Content-Type")
                data = response.read()
                return data if method == "HEAD" else json.loads(data)

            try:
                assert request("/", "HEAD") == b""
                catalog = request("/api/catalog")
                assert request("/health") == {
                    "status": "ok", "service": "ouros-help-center", "doc_count": len(catalog)
                }
                assert {doc["category"] for doc in catalog} == {
                    "tutorials", "how-to", "reference", "explanation"
                }
                assert any(doc["id"] == "ouros-cli-reference" for doc in catalog)
                reference = request("/api/doc?id=ouros-cli-reference")["html"]
                assert "Demo summary" in reference
                assert "ouros-demo" in reference
                assert request("/api/search?q=")["count"] == 0
                results = request("/api/search?q=NEEDLE")["results"]
                assert len(results) == 5 and results[-1]["id"] == "sota-manual"
            finally:
                connection.close()
                server.shutdown()
                thread.join()


class HelpCenterTests(unittest.TestCase):
    def test_reference_sources(self) -> None:
        root = Path(__file__).resolve().parents[2]
        reference, _ = runpy.run_path(str(root / "scripts/ai/aq-help-center"))["cli_reference"]()
        listed = set(re.findall(r"^- (ouros-\S+)", reference, re.M))
        nix = (root / "nix/modules/core/ouros-cli.nix").read_text()
        valid = {path.name for path in (root / "scripts").rglob("ouros-*")
                 if path.is_file() and not path.is_symlink() and path.stat().st_mode & 0o111}
        valid.update(re.findall(r'/bin/(ouros-[\w-]+)"', nix))
        for names in re.findall(r"for cmd in (.+); do", nix):
            valid.update("ouros-" + name for name in names.split())
        if 'alias="$out/bin/ouros-' in nix:
            valid.update("ouros-" + name for name in re.findall(r'/bin/aq-([\w-]+)"', nix))
        self.assertFalse(listed - valid, sorted(listed - valid))
        for name in ("land", "qa", "alerts", "hints", "report", "grade", "utcp-export",
                     "release-attest", "frontier-triage"):
            self.assertIn("ouros-" + name, listed)

    def test_backend(self) -> None:
        main()

    def test_frontend(self) -> None:
        script = Path(__file__).resolve().parents[1] / "ai" / "aq-help-center"
        page = runpy.run_path(str(script))["HELP_HTML_TEMPLATE"]
        palette = (script.parents[2] / "assets/ouros-command-palette.js").read_text()
        self.assertIn("event.ctrlKey || event.metaKey", palette)
        self.assertIn('event.key.toLowerCase() !== "k"', palette)
        for marker in (
            'id="sidebar"', "Tutorials", "How-To Guides", "Reference", "Explanation",
            "CLI Catalog", 'id="searchModal"', '<script defer src="/assets/ouros-command-palette.js"></script>',
            "/api/search?q=", "ArrowUp", "ArrowDown", "Enter", "Escape",
            "snippet.textContent", "button.textContent = doc.title", 'id="toc"',
            "scrollspy", "h2,h3", "pre code", "navigator.clipboard.writeText",
            "document.createElement('template')", "ALLOWED_TAGS.test(element.tagName)",
            "element.removeAttribute(attr.name)", "https?:[/][/]|[/](?![/])|#)/i.test(href)",
            "setAttribute('aria-current', 'location')", "setAttribute('aria-current', 'page')",
            "removeAttribute('aria-current')", "currentDocId = id",
            "if (id !== currentDocId) loadDoc(id);",
            "Copied", "history.pushState", "onpopstate",
        ):
            self.assertIn(marker, page)
        self.assertEqual(page.count("<script>"), 1)
        self.assertEqual(page.count("</script>"), 2)
        js = page.split("<script>")[1].split("</script>")[0]
        node = shutil.which("node")
        if node:
            subprocess.run([node, "--check"], input=js, text=True, check=True)
        else:
            self.assertEqual(js.count("{"), js.count("}"))


if __name__ == "__main__":
    unittest.main()
