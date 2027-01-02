#!/usr/bin/env python3
"""Check user guides for canonical Ouros CLI commands."""

import re
from pathlib import Path

guides = Path(__file__).resolve().parents[2] / "docs/user-guides"
commands = ("qa", "report", "pm-tracker", "approve", "hints", "alerts")
missing = {"ouros-" + command.removeprefix("pm-") for command in commands}
errors = []
for name in ("keyboard-shortcuts.md", "AQ-OS-SOTA-USER-MANUAL.md", "quick-start.md"):
    content = (guides / name).read_text(encoding="utf-8")
    for command in commands:
        if re.search(rf"(?<![\w-])aq-{command}(?![\w-])", content):
            errors.append(f"{name}: legacy aq-{command}")
    missing.difference_update(re.findall(r"(?<![\w-])ouros-[\w-]+", content))

errors.extend(f"Missing {command}" for command in sorted(missing))
if errors:
    raise SystemExit("\n".join(errors))
print("PASS: three guides cover all six canonical commands without legacy names")
