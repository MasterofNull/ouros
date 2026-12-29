#!/usr/bin/env python3
"""Hermetic HTTP tests for Diataxis discovery, /api/search, HEAD, /health, and CLI catalog."""
import http.client
import json
import runpy
import tempfile
import threading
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
                assert "Demo summary" in request("/api/doc?id=ouros-cli-reference")["html"]
                assert request("/api/search?q=")["count"] == 0
                results = request("/api/search?q=NEEDLE")["results"]
                assert len(results) == 5 and results[-1]["id"] == "sota-manual"
            finally:
                connection.close()
                server.shutdown()
                thread.join()


if __name__ == "__main__":
    main()
