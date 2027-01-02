#!/usr/bin/env python3
"""Check merge queue job eligibility and domain PR paths."""

import json
from pathlib import Path

import yaml


def main():
    root = Path(__file__).resolve().parents[2]
    required = set(json.loads((root / "config/required-checks.json").read_text())["required"])
    workflows = root / ".github/workflows"
    nix = yaml.safe_load((workflows / "nix-build.yml").read_text())
    triggers = nix.get("on", nix.get(True))
    assert "pull_request" not in triggers
    assert {"schedule", "workflow_dispatch"} <= triggers.keys()
    assert nix["concurrency"]["cancel-in-progress"] is True
    review = yaml.safe_load((workflows / "review-disposition.yml").read_text())
    assert review["concurrency"]["cancel-in-progress"] is False

    domains = ("memory-benchmarks", "confine-tests", "harness-sdk-release")
    skipped = found = 0
    for name in ("test", "security", *domains):
        path = Path(".github/workflows") / f"{name}.yml"
        workflow = yaml.safe_load((root / path).read_text())
        events = workflow.get("on", workflow.get(True))
        if name in domains:
            paths = events["pull_request"].get("paths") or []
            assert paths and str(path) in paths, path
            continue
        assert {"merge_group", "pull_request"} <= events.keys(), path
        jobs = workflow["jobs"]
        if name == "security":
            scan = jobs["nix-closure-vuln-scan"]
            assert "closure-changes" in scan["needs"]
            assert scan["if"] == "needs.closure-changes.outputs.scan == 'true'"
            assert jobs["closure-changes"]["if"] == (
                "github.event_name != 'merge_group' && github.event_name != 'pull_request'"
            )
            assert workflow["concurrency"]["cancel-in-progress"] == (
                "${{ github.event_name == 'pull_request' || github.event_name == 'push' }}"
            )
        protected = {key for key, job in jobs.items() if job.get("name") in required}
        found += len(protected)
        pending = list(protected)
        while pending:
            needs = jobs[pending.pop()].get("needs", [])
            for dependency in [needs] if isinstance(needs, str) else needs:
                if dependency not in protected:
                    protected.add(dependency)
                    pending.append(dependency)
        for key, job in jobs.items():
            if key in protected:
                assert "if" not in job, key
            elif "github.event_name != 'merge_group'" in job.get("if", ""):
                skipped += 1
    assert found == 8, found
    assert skipped >= 10, skipped
    print(f"PASS: 5 workflows, {found} required jobs, {skipped} gated jobs, 3 PR filters")


if __name__ == "__main__":
    main()
