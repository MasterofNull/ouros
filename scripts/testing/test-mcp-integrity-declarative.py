#!/usr/bin/env python3
"""Verify the generation-specific MCP baseline and detect source tampering."""

import hashlib
import os
from pathlib import Path
import subprocess
import tempfile


def main():
    root = Path(__file__).resolve().parents[2]
    module = root / "nix/modules/services/mcp-servers.nix"
    subprocess.run(["nix-instantiate", "--parse", module], stdout=subprocess.DEVNULL, check=True)
    source = module.read_text()
    assert 'pkgs.runCommand "ai-mcp-source-baseline.sha256"' in source
    assert '"MCP_INTEGRITY_BASELINE=${mcpIntegrityBaseline}"' in source
    assert "/mcp-source-baseline.sha256" not in source
    print("Nix baseline checks passed")

    with tempfile.TemporaryDirectory() as directory:
        base = Path(directory)
        server = base / "servers"
        server.mkdir()
        target = server / "example.py"
        target.write_text("pass\n")
        baseline = base / "baseline"
        digest = hashlib.sha256(target.read_bytes()).hexdigest()
        baseline.write_text(f"{digest}  {target}\n")
        baseline.chmod(0o444)
        env = dict(os.environ, MCP_SERVER_DIR=str(server), MCP_INTEGRITY_BASELINE=str(baseline),
                   MCP_INTEGRITY_ALERT_DIR=str(base / "alerts"), STATE_DIRECTORY=str(base))

        def check(status, message):
            result = subprocess.run(["bash", root / "scripts/testing/check-mcp-integrity.sh"],
                                    env=env, capture_output=True, text=True)
            output = result.stdout + result.stderr
            print(output, end="")
            assert result.returncode == status and message in output
            assert baseline.read_text() == f"{digest}  {target}\n"

        check(0, "PASS")
        target.write_text("changed\n")
        check(1, "ALERT: 1 changed, 0 missing")
        target.rename(base / "moved.py")
        check(1, "ALERT: 0 changed, 1 missing")


if __name__ == "__main__":
    main()
