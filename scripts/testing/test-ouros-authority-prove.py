#!/usr/bin/env python3
"""Exercise authority decisions and proof rejection."""

import json
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest
from collections.abc import Callable
from pathlib import Path
from typing import cast

CLI = Path(__file__).resolve().parents[1] / "governance/ouros-authority-prove"
POLICY = runpy.run_path(str(CLI))


class AuthorityTest(unittest.TestCase):
    def test_exhaustive(self) -> None:
        result = subprocess.check_output([sys.executable, str(CLI), "--json"])
        self.assertEqual(
            json.loads(result),
            {
                "lean_checked": False,
                "status": "pass",
                "cases_checked": 64,
                "violations": 0,
                "lean_sorry_count": 0,
            },
        )

    def test_receipt(self) -> None:
        publish = cast(
            Callable[[str, str, str, str], bool], POLICY["can_publish_receipt"]
        )
        self.assertFalse(publish("a", "a", "x", "x"))
        self.assertFalse(publish("a", "b", "x", "y"))

        for values in [("", "b", "x", "x"), ("a", "", "x", "x"), ("a", "b", "", "")]:
            self.assertFalse(publish(*values))
        enable = cast(Callable[[bool], bool], POLICY["can_enable_capability"])
        self.assertFalse(enable(False))
        self.assertTrue(enable(True))

    def test_installed(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            cli = root / "bin" / CLI.name
            proof = root / "share/ouros/Authority.lean"
            cli.parent.mkdir()
            proof.parent.mkdir(parents=True)
            shutil.copy(CLI, cli)
            shutil.copy(CLI.parents[2] / "formal/ouros-authority/Authority.lean", proof)
            command = [sys.executable, str(cli), "--json", "--run-lean"]
            valid = """'no_self_review' depends on axioms: [propext]
'exact_sha_binding' depends on axioms: [propext]
'owner_only_irreversible' depends on axioms: [propext]
'deny_by_default_intake' does not depend on any axioms
authority-ok"""
            for code, output in (
                (None, ""),
                (0, valid),
                (1, valid),
                (0, ""),
                (0, valid.replace("authority-ok", "missing")),
                (0, valid.split("\n", 1)[1]),
                (0, valid.replace("propext", "sorryAx")),
                (0, valid.replace("propext", "Lean.ofReduceBool")),
            ):
                if code is not None:
                    stub = root / "lean"
                    stub.write_text(
                        f'#!{sys.executable}\nimport sys\nassert sys.argv[1] == "-DwarningAsError=true"\ncheck = open(sys.argv[-1]).read()\nassert all(x in check for x in ("#print axioms", "@_root_.no_self_review", "_root_.IO.println"))\nprint({output!r})\nsys.exit({code})'
                    )
                    stub.chmod(0o700)
                result = subprocess.run(
                    command, env={"PATH": folder}, capture_output=True, check=False
                )
                self.assertEqual(
                    result.returncode, 0 if code == 0 and output == valid else 2
                )
                self.assertEqual(
                    json.loads(result.stdout)["lean_checked"], code is not None
                )

    def test_execution(self) -> None:
        execute = cast(Callable[[str, str], bool], POLICY["can_execute"])
        self.assertFalse(execute("", "routine"))
        self.assertFalse(execute("owner", ""))
        self.assertFalse(execute("agent", "irreversible"))

    def rejected_source(self, extra: str) -> int:
        source = CLI.parents[2] / "formal/ouros-authority/Authority.lean"
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "Authority.lean"
            path.write_text(source.read_text() + "\n" + extra)
            result = subprocess.run(
                [sys.executable, str(CLI), "--json", "--source", str(path)],
                capture_output=True,
                check=False,
            )
            self.assertEqual(result.returncode, 2)
            return json.loads(result.stdout)["lean_sorry_count"]

    def test_prime_identifier_before_char(self) -> None:
        extra = """def f (_ : Nat) (_ : Char) := 0
def a' := 0
def x := f a' '"'
example : True := by sorry
def y := f a' '"'
"""
        self.assertEqual(self.rejected_source(extra), 1)

    def test_interpolation_whitespace(self) -> None:
        for prefix in ("s!", "m!", "f!"):
            for gap in (" ", "\n", "/- comment -/"):
                with self.subTest(prefix=prefix, gap=gap):
                    self.rejected_source('def message := ' + prefix + gap + '"{(by sorry : String)}"')

    def test_injection(self) -> None:
        source = CLI.parents[2] / "formal/ouros-authority/Authority.lean"
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "Authority.lean"
            original = source.read_text()
            signature = " ".join(original.split()).split("theorem no_self_review", 1)[1]
            signature = "theorem no_self_review" + signature.split(":=", 1)[0] + ":="
            fake = (
                original.replace("no_self_review", "missing")
                + f'\ndef fake := "{signature}"'
            )
            path.write_text(fake)
            self.assertEqual(
                subprocess.run(
                    [sys.executable, str(CLI), "--source", str(path)], capture_output=True, check=False
                ).returncode,
                2,
            )
            for extra in (
                'have _ := "--"; sorry',
                'def a := "/-"\naxiom',
                "native_decide",
                "sorryAx",
                "«sorryAx»",
                """def a := '"'
sorry
def b := '"'""",
                'local notation "ok" => true',
                'def message := s!"{by sorry}"',
                'def message := m!"{by sorry}"',
                'def message := f!"{by sorry}"',
                "import Lean",
                "#eval 1",
                "namespace Shadow",
                "unsafe",
                "axiom",
                "admit",
                "extern",
                "implemented_by",
                "",
            ):
                path.write_text(
                    original + "\n" + extra
                    if extra
                    else original.replace("no_self_review", "missing")
                )
                result = subprocess.run(
                    [sys.executable, str(CLI), "--source", str(path)],
                    capture_output=True,
                    check=False,
                )
                self.assertEqual(result.returncode, 2)
            path.write_text(original + "-- sorry\n/- sorry /- admit -/ -/\n")
            subprocess.check_output([sys.executable, str(CLI), "--source", str(path)])
            path.write_text(source.read_text() + "\nexample : True := by sorry\n")
            result = subprocess.run(
                [sys.executable, str(CLI), "--json", "--source", str(path)],
                capture_output=True,
                check=False,
            )
            self.assertEqual(result.returncode, 2)
            self.assertEqual(json.loads(result.stdout)["lean_sorry_count"], 1)


if __name__ == "__main__":
    unittest.main()
