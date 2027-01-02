#!/usr/bin/env python3
"""Exercise the privacy shield against the repository and a tracked SDK fixture."""
import os
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

root = Path(__file__).resolve().parents[2]
guard = root / "scripts/governance/tier0.d/check-no-covert-telemetry.sh"
with tempfile.TemporaryDirectory(dir=root) as directory:
    work = Path(directory).resolve()
    subprocess.run(["python3", root / "scripts/security/ouros-sanitize", "rpz",
                    "--input", root / "config/privacy/ai-telemetry-blocklist.txt",
                    "--output", work / "zone"], check=True)
    zone_hosts = {
        line.split()[0]
        for line in (work / "zone").read_text().splitlines()
        if line.strip() and not line.lstrip().startswith(";")
    }
    assert zone_hosts.issuperset({"statsig.anthropic.com"})
    print("PASS RPZ")
    argv = json.loads(subprocess.check_output([root / "scripts/security/ouros-ai-jail",
                                               "--dry-run", "--workdir", work, "--", "true"]))
    index = argv.index("/etc/machine-id")
    assert argv[index - 2] == "--ro-bind" and argv[index - 1].startswith("/tmp/")
    assert argv[argv.index("--bind") + 1:][:2] == [str(work)] * 2
    assert str(Path.home().resolve()) in argv and not any(".ssh" in arg for arg in argv)
    rejected = subprocess.run([root / "scripts/security/ouros-ai-jail",
                               "--dry-run", "--workdir", "/tmp", "--", "true"], capture_output=True)
    assert rejected.returncode == 2 and b"unsafe workdir under /tmp" in rejected.stderr
    print("PASS jail dry run")
    if shutil.which("bwrap"):
        subprocess.run([root / "scripts/security/ouros-ai-jail", "--self-test"], check=True)
        home = work / "home"
        client = home / ".local/bin/client"
        client.parent.mkdir(parents=True)
        (home / ".ssh").mkdir()
        client.write_text('#!/bin/sh\nset -e\ntest ! -e "$HOME/.ssh"\necho PASS home CLI and hidden SSH\n')
        client.chmod(0o755)
        project = work / "project"
        project.mkdir()
        subprocess.run([root / "scripts/security/ouros-ai-jail", "--workdir", project, "--", client],
                       env=dict(os.environ, HOME=str(home)), check=True)
    subprocess.run(["bash", guard], cwd=root, check=True)
    subprocess.run(["git", "init", "-q"], cwd=work, check=True)
    (work / "tests").mkdir()
    (work / "tests/foo.py").write_text("import posthog\n")
    for suffix in ("mjs", "cjs"):
        module = work / f"client.{suffix}"
        module.write_text("import '@datadog/browser-rum'\n")
        subprocess.run(["git", "add", module.name], cwd=work, check=True)
        result = subprocess.run(["bash", guard], cwd=work, capture_output=True)
        assert result.returncode == 1 and module.name.encode() in result.stdout, result
        module.write_text("")
    fixture = work / "client.py"
    for source, status in [('# we never use datadog\n"""import posthog"""', 0),
                           ("import os, sentry_sdk", 1),
                           ('import importlib\nimportlib.import_module("posthog")', 1)]:
        fixture.write_text(source)
        subprocess.run(["git", "add", "client.py", "tests/foo.py"], cwd=work, check=True)
        result = subprocess.run(["bash", guard], cwd=work, capture_output=True)
        assert result.returncode == status and b"tests/foo.py" not in result.stdout, result
    print("PASS mixed import, dynamic import, comments, docstrings and root tests")
    fixture.write_text("import sentry_sdk\n")
    (work / "scripts").mkdir()
    (work / "scripts/aq-client").write_text("#!/usr/bin/env python3\nimport sentry_sdk\n")
    subprocess.run(["git", "add", "client.py", "scripts/aq-client"], cwd=work, check=True)
    result = subprocess.run(["bash", guard], cwd=work, capture_output=True)
    assert result.returncode == 1 and b"client.py" in result.stdout and b"scripts/aq-client" in result.stdout
    print("PASS SDK guard and rejection")
logging = (root / "nix/modules/core/logging.nix").read_text()
assert "-w /sys/devices/virtual/dmi/id -p ra -k aq_fingerprint_probe" in logging
assert "-w /sys/class/dmi/id" not in logging
assert "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC" in (root / "nix/home/base.nix").read_text()
print("PASS Nix declarations")
