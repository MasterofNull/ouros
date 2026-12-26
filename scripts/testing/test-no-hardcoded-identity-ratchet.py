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


def seed_minimal_repo(fake: Path) -> Path:
    (fake / "nix/modules/services").mkdir(parents=True)
    (fake / "nix/hosts/_example").mkdir(parents=True)
    (fake / "nix/hosts/community").mkdir(parents=True)
    (fake / "scripts/deploy").mkdir(parents=True)
    (fake / "scripts/deploy/ouros-host-init").write_text("#!/usr/bin/env python3\n", encoding="utf-8")
    return fake / "nix/modules/services/sample.nix"


def main() -> None:
    # 1. Live repo must pass
    res = run_check(ROOT)
    assert res.returncode == 0, f"expected PASS on repo, got rc={res.returncode}: {res.stdout}\n{res.stderr}"

    with tempfile.TemporaryDirectory() as tmp:
        # 2. Missing targets must fail closed (wrong REPO_ROOT cannot silently PASS)
        empty = Path(tmp) / "empty"
        empty.mkdir()
        miss = run_check(empty)
        assert miss.returncode != 0 and "required target missing" in miss.stderr, miss.stderr

        fake = Path(tmp) / "fake"
        mod = seed_minimal_repo(fake)

        # 3. Hardcoded User = "hyperd" must fail closed
        mod.write_text('{ serviceConfig.User = "hyperd"; }\n', encoding="utf-8")
        bad = run_check(fake)
        assert bad.returncode != 0 and "sample.nix:1:" in bad.stderr, bad.stderr

        # 4. Quoted '#' before hardcoded identity must NOT hide the violation
        mod.write_text('description = "a#b"; serviceConfig.User = "hyperd";\n', encoding="utf-8")
        quoted_hash = run_check(fake)
        assert quoted_hash.returncode != 0 and "sample.nix:1:" in quoted_hash.stderr, quoted_hash.stderr

        # 5. Inline assignment after example = must NOT be exempted
        mod.write_text('example = "/home/hyperd/repo"; User = "hyperd";\n', encoding="utf-8")
        inline_ex = run_check(fake)
        assert inline_ex.returncode != 0 and "sample.nix:1:" in inline_ex.stderr, inline_ex.stderr

        # 6. Full-line comments and standalone example = docstrings must be allowed
        mod.write_text('# historical note about hyperd\nexample = "/home/hyperd/repo";\n', encoding="utf-8")
        ok = run_check(fake)
        assert ok.returncode == 0, ok.stderr

    print("PASS check-no-hardcoded-identity ratchet (repo clean, fail-closed missing targets, quoted-# & inline-example caught)")


if __name__ == "__main__":
    main()
