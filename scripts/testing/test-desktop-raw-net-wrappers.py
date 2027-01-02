#!/usr/bin/env python3
"""Check desktop network capabilities and the Sniffnet browser boundary."""

from pathlib import Path
import subprocess
import unittest


DESKTOP = Path(__file__).resolve().parents[2] / "nix/modules/roles/desktop.nix"


class DesktopWrappers(unittest.TestCase):
    def test_sniffnet(self):
        source = DESKTOP.read_text()
        wrappers = source.split("security.wrappers = let", 1)[1].split("\n    };", 1)[0]
        self.assertIn('sniffnet = rawNet "${sniffnetWrapped}/bin/sniffnet";', wrappers)
        build = " ".join(wrappers.replace(chr(92), " ").split())
        self.assertNotRegex(build, r"#!/bin/sh|writeShellScript")
        self.assertIn('nativeBuildInputs = [pkgs.makeBinaryWrapper];', build)
        self.assertIn(
            'makeBinaryWrapper "${pkgs.util-linux}/bin/setpriv" "$out/libexec/sniffnet-shims/xdg-open" '
            '--add-flags "--inh-caps=-all" --add-flags "--ambient-caps=-all" '
            '--add-flags "--" --add-flags "${pkgs.xdg-utils}/bin/xdg-open"', build)
        self.assertIn(
            'makeBinaryWrapper "${pkgs.util-linux}/bin/setpriv" "$out/libexec/sniffnet-shims/zenity" '
            '--add-flags "--inh-caps=-all" --add-flags "--ambient-caps=-all" '
            '--add-flags "--" --add-flags "${pkgs.zenity}/bin/zenity"', build)
        self.assertIn(
            'makeBinaryWrapper "${pkgs.sniffnet}/bin/sniffnet" "$out/bin/sniffnet" '
            '--prefix PATH : "$out/libexec/sniffnet-shims"', build)

    def test_parse(self):
        subprocess.run(["nix-instantiate", "--parse", DESKTOP], stdout=subprocess.DEVNULL, check=True)


if __name__ == '__main__':
    unittest.main()
