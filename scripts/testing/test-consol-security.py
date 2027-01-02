#!/usr/bin/env python3
"""Check security CLI promotion, compatibility and command discovery."""

import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


SCRIPTS = Path(__file__).resolve().parents[1]


class SecurityCommands(unittest.TestCase):
    def test_install_phase_indentation(self):
        package = (SCRIPTS.parent / "nix/modules/core/ouros-cli.nix").read_text()
        phase = package.split("installPhase = ''\n", 1)[1].split("\n    '';", 1)[0]
        for line in phase.splitlines():
            if line.strip():
                self.assertTrue(line.startswith("      "), line)
        wrapper = phase.split('cat > "$out/bin/ouros-closure-scan" <<EOF', 1)[1].split("EOF", 1)[0]
        self.assertIn('export OUROS_REPO_ROOT=', wrapper)
        self.assertIn('${OUROS_REPO_ROOT:-${config.mySystem.mcpServers.repoPath}}', wrapper)
        self.assertIn('exec ${pkgs.python3}/bin/python3 ${../../../scripts/security/ouros-closure-scan}', wrapper)

    def test_closure_scan_repo_root(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            result = subprocess.check_output(
                ["python3", "-c", "import runpy, sys; print(runpy.run_path(sys.argv[1])['REPO_ROOT'])",
                 SCRIPTS / "security/ouros-closure-scan"],
                env={**os.environ, "OUROS_REPO_ROOT": str(root / ".." / root.name)},
                text=True,
            )
            self.assertEqual(result.strip(), str(root.resolve()))

    def test_packaged_origins(self):
        with tempfile.TemporaryDirectory() as directory:
            binary = Path(directory) / "bin"
            binary.mkdir()
            shutil.copy2(SCRIPTS / "ai/lib/advisory_origins.py", binary)
            origins = Path(directory) / "share/ouros/config/advisory-origins.json"
            origins.parent.mkdir(parents=True)
            shutil.copy2(SCRIPTS.parent / "config/advisory-origins.json", origins)
            output = subprocess.check_output(
                ["python3", "-c", "from advisory_origins import DEFAULT_ORIGINS; print(DEFAULT_ORIGINS)"],
                cwd=binary, text=True,
            )
            self.assertEqual(Path(output.strip()), origins.resolve())
            self.assertTrue(origins.is_file())

    def test_packaged_dispatch(self):
        with tempfile.TemporaryDirectory() as directory:
            binary = Path(directory) / "pkg/bin"
            binary.mkdir(parents=True)
            command = shutil.copy2(SCRIPTS / "system/ouros", binary)
            result = subprocess.run(
                [command, "closure-scan", "--help"],
                env={**os.environ, "OUROS_REPO_ROOT": str(SCRIPTS.parent)},
                capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)

            shutil.copy2(SCRIPTS / "security/ouros-closure-scan", binary)
            env = os.environ.copy()
            env.pop("OUROS_REPO_ROOT", None)
            packaged = subprocess.run(
                [command, "closure-scan", "--help"],
                env=env, capture_output=True, text=True,
            )
            self.assertEqual(packaged.returncode, 0, packaged.stderr)
            self.assertEqual(packaged.stdout, result.stdout)

    def test_packaged_advisory_root(self):
        package = (SCRIPTS.parent / "nix/modules/core/ouros-cli.nix").read_text()
        wrapper = package.split('cat > "$out/bin/ouros-advisory-sync" <<EOF', 1)[1].split("EOF", 1)[0]
        self.assertIn('export OUROS_REPO_ROOT=', wrapper)
        self.assertIn('${OUROS_REPO_ROOT:-${config.mySystem.mcpServers.repoPath}}', wrapper)
        self.assertIn('export PYTHONPATH="$out/bin"', wrapper)
        self.assertIn('exec ${cliPython}/bin/python3 ${../../../scripts/security/ouros-advisory-sync}', wrapper)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            script = shutil.copy2(SCRIPTS / "security/ouros-advisory-sync", directory)
            for module in ("advisory_records.py", "advisory_origins.py"):
                shutil.copy2(SCRIPTS / "ai/lib" / module, directory)
            output = subprocess.check_output(
                ["python3", "-c", "import runpy, sys; d = runpy.run_path(sys.argv[1]); "
                 "print(d['REPO'], d['DEFAULT_PROMOTION_LEDGER']) ", script],
                env=dict(os.environ, OUROS_REPO_ROOT=directory, PYTHONPATH=directory),
                text=True,
            )
            self.assertEqual(output.split(), [
                str(root), str(root / ".agent/state/advisory-promotions.json"),
            ])

    def test_packaged_help(self):
        package = (SCRIPTS.parent / "nix/modules/core/ouros-cli.nix").read_text()
        self.assertIn(
            "cliPython = pkgs.python3.withPackages (import ../../lib/cli-python-packages.nix);",
            package,
        )
        wrapper = package.split('cat > "$out/bin/ouros-advisory-sync" <<EOF', 1)[1].split("EOF", 1)[0]
        self.assertIn("exec ${cliPython}/bin/python3 ${../../../scripts/security/ouros-advisory-sync}", wrapper)
        with tempfile.TemporaryDirectory() as directory, tempfile.TemporaryDirectory() as repo:
            self.assertIn('install -m 0644 ${../../../scripts/ai/lib/advisory_records.py} "$out/bin/advisory_records.py"', package)
            self.assertIn('install -m 0644 ${../../../scripts/ai/lib/advisory_origins.py} "$out/bin/advisory_origins.py"', package)
            shutil.copy2(SCRIPTS / "ai/lib/advisory_records.py", directory)
            shutil.copy2(SCRIPTS / "ai/lib/advisory_origins.py", directory)
            for name in ("cred-radar", "owner-sign", "advisory-sync"):
                canonical = f"ouros-{name}"
                self.assertNotRegex(package, rf"ln\s+[^\n]*aq-{name}\s+[^\n]*{canonical}")
                for filename in (canonical, f"aq-{name}"):
                    target = Path(directory) / filename
                    if filename == "ouros-advisory-sync":
                        target.write_text(
                            '#!/usr/bin/env bash\n'
                            'export PYTHONPATH="$PWD"\n'
                            f'exec python3 "{SCRIPTS / "security" / canonical}" "$@"\n'
                        )
                        target.chmod(0o755)
                    elif filename == "aq-advisory-sync":
                        self.assertIn('ln -sf ouros-advisory-sync "$out/bin/aq-advisory-sync"', package)
                        target.symlink_to(canonical)
                    else:
                        self.assertIn(
                            f'install -m 0755 ${{../../../scripts/security/{filename}}} "$out/bin/{filename}"',
                            package,
                        )
                        shutil.copy2(SCRIPTS / "security" / filename, directory)
                    result = subprocess.run(
                        [Path(directory) / filename, "--help"],
                        env=dict(os.environ, OUROS_REPO_ROOT=repo, PYTHONPATH=directory),
                        cwd=directory, capture_output=True, text=True,
                    )
                    self.assertNotIn("RecursionError", result.stderr)
                    self.assertNotIn("ImportError", result.stderr)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertIn("usage:", result.stdout.lower())

    def test_commands(self):
        commands = subprocess.check_output([SCRIPTS / "system/ouros", "--list"], text=True)
        for name in ("closure-scan", "cred-radar", "owner-sign", "advisory-sync"):
            with self.subTest(name=name):
                canonical = SCRIPTS / "security" / f"ouros-{name}"
                shim = canonical.with_name(f"aq-{name}")
                self.assertIn(name, commands.splitlines())
                for path in (canonical, shim):
                    self.assertTrue(path.is_file() and os.access(path, os.X_OK))
                    compile(path.read_bytes(), str(path), "exec")
                with tempfile.TemporaryDirectory() as directory:
                    entry = Path(directory) / shim.name
                    entry.write_bytes(shim.read_bytes())
                    entry.with_name(canonical.name).write_text(
                        "import sys\nprint(__name__, *sys.argv[1:])\n"
                    )
                    output = subprocess.check_output(["python3", entry, "probe"], text=True)
                    self.assertEqual(output, "__main__ probe\n")


if __name__ == "__main__":
    unittest.main()
