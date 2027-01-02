#!/usr/bin/env python3
"""Check System Atlas links in isolated aq-wiki output."""
import re
import runpy
import tempfile
from pathlib import Path

root = Path(__file__).resolve().parents[2]
wiki = runpy.run_path(str(root / "scripts/ai/aq-wiki"))
init = wiki["cmd_init"]
state = init.__globals__
prefix = state["SUBSYSTEMS"]["governance"]["prefix"]
if isinstance(prefix, (list, tuple)):
    prefix = prefix[0]
node = {"id": "file:probe", "type": "file", "name": "probe.py",
        "filePath": prefix.rstrip("/") + "/probe.py", "summary": "Probe"}
state["_load_graph"] = lambda: {"nodes": [node], "metadata": {"generated": "fixture"}}
metadata = {}
state["_load_meta"] = lambda: metadata
state["_save_meta"] = metadata.update
state["_git_changed_paths_since"] = lambda _: [node["filePath"]]
state["_record_body_hashes"] = lambda meta, nodes: None
with tempfile.TemporaryDirectory() as temp:
    output = Path(temp) / ".understand-anything/wiki"
    state["_WIKI_DIR"] = output
    def check(page):
        _, section = (output / page).read_text().split("## System Atlas & Core Surfaces")
        assert "System Atlas & 2027-01-01 Architecture" in section
        assert "Ouros architecture" in section
        links = set(re.findall(r"\]\(../../([^)]+)\)", section))
        assert links == {
            "docs/architecture/", ".agent/skills/understand-anything/SKILL.md",
            "docs/operations/compounding-roi-priority-sop.md",
            "scripts/governance/ouros-preflight", "scripts/governance/lib/ci_checks_loader.py",
            "config/ci-checks.d/",
        }
        for link in links:
            assert (root / link).exists(), link
    init(force=True)
    check("README.md")
    check("governance.md")
    node["summary"] = "Updated probe"
    state["cmd_update"]()
    assert "Updated probe" in (output / "governance.md").read_text()
    check("governance.md")
print("Atlas bridge OK")
