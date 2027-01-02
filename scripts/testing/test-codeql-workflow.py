#!/usr/bin/env python3
"""Check the CodeQL merge queue contract without external dependencies."""

import re
from pathlib import Path

workflow = Path(__file__).resolve().parents[2] / ".github/workflows/codeql.yml"
source = workflow.read_text(encoding="utf-8")
lines = source.splitlines()

required = (
    "on:",
    "  push: { branches: [main] }",
    "  pull_request: { branches: [main] }",
    "  merge_group: {}",
    "permissions:",
    "  contents: read",
    "    name: Analyze (${{ matrix.language }})",
    "        language: [actions, javascript-typescript, python, rust]",
    "    permissions:",
    "      contents: read",
    "      security-events: write",
)
for line in required:
    if line not in lines:
        raise SystemExit(f"Missing workflow contract line: {line}")

actions = re.findall(r"\buses\s*:\s*([^\s,#}]+)", source)
if len(actions) != 3 or any(
    not re.fullmatch(r"[^@]+@[a-fA-F0-9]{40}", action) for action in actions
):
    raise SystemExit("Expected three actions pinned to full commit SHAs")

print("PASS: CodeQL triggers, Python check name, permissions and three SHA pins")
