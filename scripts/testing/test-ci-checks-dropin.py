#!/usr/bin/env python3
"""Exercise CI fragment discovery, execution and rejection."""
import json
import os
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[2]
RUN = ["bash", "scripts/governance/run-ci-checks.sh"]
GROUP = ["python3", "scripts/testing/run-test-group.py", "tests-aq"]


def run(command, **env):
    return subprocess.run(command, cwd=ROOT, env={**os.environ, **env},
                          capture_output=True, text=True)


with tempfile.TemporaryDirectory() as directory:
    root = Path(directory)
    manifest = root / "ci-checks.json"
    manifest.write_text(json.dumps({"checks": [{"id": "tests-aq", "cmd": "true"}]}))
    fragments = root / "ci-checks.d"
    fragments.mkdir()
    fragment = fragments / "probe.json"
    env = dict(CI_CHECKS_MANIFEST=str(manifest), CI_MANIFEST_FILE=str(manifest))
    probe = root / "scripts/testing/test-probe.py"
    probe.parent.mkdir(parents=True)
    relative = str(probe.relative_to(root))
    fragment.write_text(json.dumps({"append_checks": {"tests-aq": {
        "tests": [relative, relative], "paths": [relative, relative]}}}))
    probe.write_text("print('probe')\n")
    coverage = run(["bash", "scripts/governance/tier0.d/check-ci-test-coverage.sh"],
                   CI_TEST_ROOT=str(root), CI_WORKFLOW_DIR=str(ROOT / ".github/workflows"), **env)
    assert coverage.returncode == 0, coverage.stderr
    listing = run(RUN + ["--list", "--only", "tests-aq"], **env)
    assert listing.stdout.strip() == "tests-aq", listing
    fragment.write_text(fragment.read_text().replace(relative, str(probe)))
    for code in (0, 1):
        probe.write_text(f"raise SystemExit({code})\n")
        result = run(GROUP, **env)
        assert result.returncode == code and relative in result.stdout, result
    for invalid, error in [
        ("{", "JSONDecodeError"),
        ('{"other":1}', "invalid fragment keys"),
        ('{"checks":[{"id":"tests-aq"}]}', "duplicate check id"),
        ('{"append_checks":{"missing":{}}}', "unknown append_checks target"),
    ]:
        fragment.write_text(invalid)
        result = run(RUN + ["--list"], **env)
        assert result.returncode and error in result.stderr, result
print("PASS CI drop-ins")
