#!/usr/bin/env python3
"""Verify zero-exemption Tier-0 check-no-hardcoded-identity.sh ratchet (Slice M0)."""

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
    # 1. Live repo must pass (0 occurrences across all sterile paths)
    res = run_check(ROOT)
    assert res.returncode == 0, f"expected PASS on repo, got rc={res.returncode}: {res.stdout}\n{res.stderr}"

    with tempfile.TemporaryDirectory() as tmp:
        # 2. Missing targets must fail closed
        empty = Path(tmp) / "empty"
        empty.mkdir()
        miss = run_check(empty)
        assert miss.returncode != 0 and "required target" in miss.stderr, miss.stderr

        # 3. Wrong target type (directory in place of required file) must fail closed
        wrong_type = Path(tmp) / "wrong_type"
        (wrong_type / "nix/modules").mkdir(parents=True)
        (wrong_type / "nix/hosts/_example").mkdir(parents=True)
        (wrong_type / "nix/hosts/community").mkdir(parents=True)
        (wrong_type / "scripts/deploy/ouros-host-init").mkdir(parents=True)
        wt_res = run_check(wrong_type)
        assert wt_res.returncode != 0 and "required target file missing" in wt_res.stderr, wt_res.stderr

        fake = Path(tmp) / "fake"
        mod = seed_minimal_repo(fake)

        # 4. Code, example, quoted-#, Nix multiline, and Python multiline all fail closed
        mod.write_text('{ serviceConfig.User = "hyperd"; }\n', encoding="utf-8")
        bad_code = run_check(fake)
        assert bad_code.returncode != 0 and "sample.nix:1:" in bad_code.stderr, bad_code.stderr

        mod.write_text('{ serviceConfig.User = "hyperd_backup"; }\n', encoding="utf-8")
        bad_prefix = run_check(fake)
        assert bad_prefix.returncode != 0 and "sample.nix:1:" in bad_prefix.stderr, bad_prefix.stderr

        mod.write_text('example = "/home/hyperd/repo";\n', encoding="utf-8")
        bad_example = run_check(fake)
        assert bad_example.returncode != 0 and "sample.nix:1:" in bad_example.stderr, bad_example.stderr

        mod.write_text('description = "a#b"; serviceConfig.User = "hyperd";\n', encoding="utf-8")
        bad_hash = run_check(fake)
        assert bad_hash.returncode != 0 and "sample.nix:1:" in bad_hash.stderr, bad_hash.stderr

        mod.write_text("''\n# hyperd\n''\n", encoding="utf-8")
        bad_nix_ml = run_check(fake)
        assert bad_nix_ml.returncode != 0 and "sample.nix:2:" in bad_nix_ml.stderr, bad_nix_ml.stderr

        mod.write_text("# clean\n", encoding="utf-8")
        (fake / "scripts/deploy/ouros-host-init").write_text('#!/usr/bin/env python3\n"""\n# hyperd\n"""\n', encoding="utf-8")
        bad_py_ml = run_check(fake)
        assert bad_py_ml.returncode != 0 and "ouros-host-init:3:" in bad_py_ml.stderr, bad_py_ml.stderr
        (fake / "scripts/deploy/ouros-host-init").write_text("#!/usr/bin/env python3\n", encoding="utf-8")

        # 5. File symlink and legacy-named file both fail closed
        mod.write_text("# clean\n", encoding="utf-8")
        sym = fake / "nix/modules/services/link.nix"
        sym.symlink_to(mod)
        bad_sym = run_check(fake)
        assert bad_sym.returncode != 0 and "file symlink not permitted" in bad_sym.stderr, bad_sym.stderr
        sym.unlink()

        named = fake / "nix/modules/services/hyperd.nix"
        named.write_text("# clean\n", encoding="utf-8")
        bad_name = run_check(fake)
        assert bad_name.returncode != 0 and "hyperd.nix:0:" in bad_name.stderr, bad_name.stderr
        named.unlink()

        empty_dir = fake / "nix/modules/hyperd"
        empty_dir.mkdir()
        bad_dir = run_check(fake)
        assert bad_dir.returncode != 0 and "nix/modules/hyperd:0:" in bad_dir.stderr, bad_dir.stderr
        empty_dir.rmdir()

        # 5b. Symlink at a required directory root fails closed
        decoy = fake / "empty-decoy"
        decoy.mkdir()
        real_mods = fake / "nix/modules"
        real_mods.rename(fake / "nix/modules.bak")
        real_mods.symlink_to(decoy)
        bad_root_sym = run_check(fake)
        assert bad_root_sym.returncode != 0 and "target symlink not permitted" in bad_root_sym.stderr, bad_root_sym.stderr
        real_mods.unlink()
        (fake / "nix/modules.bak").rename(real_mods)
        decoy.rmdir()

        # 5c. UTF-16LE / NUL-byte and invalid UTF-8 encodings fail closed
        mod.write_bytes("hyperd".encode("utf-16-le"))
        bad_utf16 = run_check(fake)
        assert bad_utf16.returncode != 0 and "NUL-byte" in bad_utf16.stderr, bad_utf16.stderr

        mod.write_bytes(b"\xff\xfe\x80")
        bad_utf8 = run_check(fake)
        assert bad_utf8.returncode != 0 and "invalid UTF-8" in bad_utf8.stderr, bad_utf8.stderr

        # 6. Clean sterile file passes
        mod.write_text('{ serviceConfig.User = config.mySystem.primaryUser; }\n', encoding="utf-8")
        ok = run_check(fake)
        assert ok.returncode == 0, ok.stderr

    print("PASS check-no-hardcoded-identity ratchet (zero-exemption, fail-closed on missing/wrong-type targets)")


if __name__ == "__main__":
    main()
