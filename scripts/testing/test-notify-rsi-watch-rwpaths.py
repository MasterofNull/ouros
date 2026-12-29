#!/usr/bin/env python3
"""Check the notification watcher's writable paths without starting systemd."""
import re
import unittest
from pathlib import Path


class WatchPaths(unittest.TestCase):
    def test_optional_memory_directory(self) -> None:
        module = Path(__file__).resolve().parents[2] / "nix/modules/roles/ai-stack.nix"
        service = re.search(
            r"(?ms)^      systemd\.services\.ai-notify-rsi-watch = \{(.*?)^      \};",
            module.read_text(encoding="utf-8"),
        )
        assert service is not None
        paths = re.search(r"ReadWritePaths = \[([^]]*)\]", service.group(1))
        assert paths is not None
        self.assertIn('"-${cfg.mcpServers.repoPath}/.agent/memory"', paths.group(1).split())


if __name__ == "__main__":
    unittest.main()
