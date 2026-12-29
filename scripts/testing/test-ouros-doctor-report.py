#!/usr/bin/env python3
"""Exercise local doctor reports with an isolated command search path."""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

doctor = Path(__file__).resolve().parents[1] / "system/ouros-doctor"
with tempfile.TemporaryDirectory() as directory:
    root = Path(directory)
    bash = shutil.which("bash")
    assert bash
    (root / "bash").symlink_to(bash)
    (root / "python3").symlink_to(sys.executable)
    for command in ("curl", "wget", "nc", "ssh"):
        trap = root / command
        trap.write_text("#!/usr/bin/env bash\ntouch=1\n: > \"$PATH/network\"\nexit 1\n")
        trap.chmod(0o700)
    systemctl = root / "systemctl"
    systemctl.write_text("""#!/usr/bin/env bash
if [[ $1 == is-active ]]; then echo active; else
echo '/home/alice/a /Users/alice/b alice bob MY_TOKEN=private github_pat_example dev-disk-by-uuid.swap systemd-ask-password-wall.service sk-test123 ghp_token AKIA123 Bearer abc password=x secret=y api_key=z 192.0.2.8 2001:db8::1'
fi
""")
    systemctl.chmod(0o700)

    def run(*args: str) -> str:
        return subprocess.check_output([str(root / "bash"), doctor, *args],
                                       env={"PATH": directory, "USER": "alice", "SUDO_USER": "bob"}, text=True)

    markdown = run("--report")
    raw = run("--report-json", "-")
    report = json.loads(raw)
    assert markdown.startswith("# Ouros diagnostic report")
    assert set(report) == {"os", "kernel", "cpu", "ram", "gpu", "nixos_generation", "failed_units", "ai_stack"}
    assert report["ai_stack"]["ai-aidb"] == "active"
    for output in (markdown, raw):
        assert "<HOME>/a" in output and "<HOME>/b" in output
        assert "dev-disk-by-uuid.swap" in output
        assert "systemd-ask-password-wall.service" in output
        for private in ("alice", "bob", "private", "github_pat_example", "sk-test123", "ghp_token", "AKIA123", "Bearer abc", "password=x",
                        "secret=y", "api_key=z", "192.0.2.8", "2001:db8::1"):
            assert private not in output
    target = root / "report.md"
    assert not run("--report", str(target))
    assert target.read_text() == markdown
    systemctl.write_text("exit 1\n")
    assert json.loads(run("--report-json"))["failed_units"] == "unknown"
    for option in ("--report", "--report-json"):
        result = subprocess.run([str(root / "bash"), doctor, option, "--bad"],
                                capture_output=True, text=True, check=False)
        assert result.returncode == 2 and "Invalid report output path" in result.stderr
    assert not (root / "network").exists()
print("PASS ouros-doctor local reports")
