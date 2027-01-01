#!/usr/bin/env python3
"""Check merge queue job eligibility and domain PR paths."""

import json
from pathlib import Path

import yaml


def main():
    root = Path(__file__).resolve().parents[2]
    required = set(json.loads((root / "config/required-checks.json").read_text())["required"])
    domains = {
        "memory-benchmarks": {"ai-stack/**", "scripts/ai/**"},
        "confine-tests": {"scripts/security/**", "nix/modules/security/**"},
        "harness-sdk-release": {"ai-stack/sdk/**", "packages/**", "sdk/**"},
    }
    skipped = found = 0
    for name in ("test", "security", *domains):
        path = Path(".github/workflows") / f"{name}.yml"
        workflow = yaml.safe_load((root / path).read_text())
        events = workflow.get("on", workflow.get(True))
        if name in domains:
            assert domains[name] | {str(path)} <= set(events["pull_request"]["paths"]), path
            continue
        assert {"merge_group", "pull_request"} <= events.keys(), path
        jobs = workflow["jobs"]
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
