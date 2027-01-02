#!/usr/bin/env python3
"""Regression checks for llama-server slot storage and socket timeout."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


class SlotSave(unittest.TestCase):
    def test_options(self):
        options = (ROOT / "nix/modules/core/options.nix").read_text()
        for name, default in (
            ("slotSavePath", '"/var/lib/llama-cpp/kv-cache"'),
            ("requestTimeoutSeconds", "300"),
        ):
            block = options.partition(f"{name} = lib.mkOption {{")[2].partition("};")[0]
            self.assertIn(f"default = {default};", block)

    def test_wiring(self):
        role = (ROOT / "nix/modules/roles/ai-stack.nix").read_text()
        for fragment in (
            "d ${llamaKvCacheRoot} 0750 llama llama -",
            "llamaKvCacheRoot = llama.slotSavePath;",
            "${llamaKvCacheRoot}/${llamaPkgTag}",
            "install -d -m 0750 ${lib.escapeShellArg llamaKvCacheDir}",
            '"--slot-save-path"\n              llamaKvCacheDir',
            '"--timeout"\n              (toString llama.requestTimeoutSeconds)',
        ):
            self.assertTrue(fragment in role, fragment)

        service = re.search(
            r"(?ms)^( *)systemd\.services\.llama-cpp\s*=\s*\{(.*?)^\1\};", role
        )
        self.assertIsNotNone(service)
        directories = re.search(r"StateDirectory\s*=\s*\[([^\]]*)\]", service.group(2))
        self.assertIsNotNone(directories)
        self.assertNotIn('"llama-cpp"', directories.group(1))

    def test_profile_timeout(self):
        for path in ("nix/modules/profiles/ai-dev.nix", "nix/hosts/hyperd/facts.nix"):
            with self.subTest(path=path):
                source = (ROOT / path).read_text()
                for block in source.split("extraArgs = ")[1:]:
                    self.assertNotIn('"--timeout"', block.split("]", 1)[0])

    def test_dashboard(self):
        profile = (ROOT / "nix/modules/services/mcp-servers.nix").read_text()
        dashboard = (ROOT / "nix/modules/services/command-center-dashboard.nix").read_text()
        guarded = dashboard.partition("config = lib.mkIf (mon.enable && cc.enable) {")[2]
        self.assertNotIn("LLAMA_KV_CACHE_DIR", profile)
        self.assertTrue(
            "LLAMA_KV_CACHE_DIR = llama.slotSavePath;" in guarded,
            "Dashboard cache directory must follow slotSavePath",
        )
        for suffix in ("/", "/**"):
            self.assertIn("${llama.slotSavePath}" + suffix + " r,", profile)


if __name__ == "__main__":
    unittest.main()
