#!/usr/bin/env python3
"""Check workflow consolidation and required CI contexts."""

import json
import re
from pathlib import Path

import yaml


def main():
    root = Path(__file__).resolve().parents[2]
    workflows = root / ".github/workflows"
    assert not (workflows / "shellcheck.yml").exists()
    assert (workflows / "validate-shell-scripts.yml").is_file()
    contexts = set()
    for path in sorted(workflows.glob("*.yml")):
        workflow = yaml.safe_load(path.read_text())
        for key, job in workflow["jobs"].items():
            contexts.add(job.get("name", key))
        if path.name == "copilot-setup-steps.yml":
            continue
        events = workflow.get("on", workflow.get(True))
        if isinstance(events, str):
            events = [events]
        for event in ("pull_request", "pull_request_target"):
            if event not in events:
                continue
            concurrency = workflow["concurrency"]
            assert concurrency["group"], path
            cancel = concurrency["cancel-in-progress"]
            if path.name == "review-disposition.yml":
                assert cancel is False
                continue
            pattern = rf'''github\.event_name\s*==\s*['"]{event}['"]'''
            assert cancel is True or re.search(pattern, str(cancel)), (path, event)

    required = json.loads((root / "config/required-checks.json").read_text())
    missing = set(required["required"]) - contexts - {"Analyze (python)"}
    assert not missing, missing
    print("Workflow consolidation checks passed")


if __name__ == "__main__":
    main()
