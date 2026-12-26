#!/usr/bin/env python3
"""Verify Tier-0 check-no-hardcoded-identity.sh ratchet (Slice M0)."""

import os
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CHECK = ROOT / "scripts/governance/tier0.d/check-no-hardcoded-identity.sh"


def run_check(repo_root: Path) -> subprocess.CompletedProcess[str]:
    env = dict(os.environ)
    env["REPO_ROOT"] = str(repo_root)
    return subprocess.run(["bash", str(CHECK)], env=env, capture_output=True, text=True, check=False)


def main() -> None:
    # 1. Live repo must pass
    res = run_check(ROOT)
    assert res.returncode == 0, f"expected PASS on repo, got rc={res.returncode}: {res.stdout}\n{res.stderr}"

    # 2. Synthetic repo with hardcoded User = "hyperd" must fail closed
    with tempfile.TemporaryDirectory() as tmp:
        fake = Path(tmp)
        mod = fake / "nix/modules/services/sample.nix"
        mod.parent.mkdir(parents=True)
        mod.write_text('{ serviceConfig.User = "hyperd"; }\n', encoding="utf-8")
        bad = run_check(fake)
        assert bad.returncode != 0 and "sample.nix:1:" in bad.stderr, f"expected FAIL on hardcoded user: {bad.stderr}"

        # 3. Comment-only and example-only lines must be allowed
        mod.write_text('# historical note about hyperd\nexample = "/home/hyperd/repo";\n', encoding="utf-8")
        ok = run_check(fake)
        assert ok.returncode == 0, f"expected PASS on comment/example-only file: {ok.stderr}"

    print("PASS check-no-hardcoded-identity ratchet (repo clean, hardcoded user rejected, comments/examples allowed)")


if __name__ == "__main__":
    main()
