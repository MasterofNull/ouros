#!/usr/bin/env bash
# Reject telemetry SDK imports in tracked application sources.
set -euo pipefail
sdk='(sentry_sdk|@datadog/|@statsig/|@sentry/|analytics-node|@segment/|statsig|datadog|posthog|mixpanel)'
pattern="(from|import|require|use|extern crate|__import__)[[:space:](]*['\"]?$sdk"
if git grep -nE "$pattern" --  '*.js' '*.mjs' '*.cjs' '*.ts' '*.rs' '*.tsx' '*.jsx' ':!tests/**' ':!**/tests/**' ':!config/privacy/**' ':!**/test/**' ':!**/testing/**' ':!**/docs/**' ':!**/test_*' ':!**/*.test.*'; then
    exit 1
else
    status=$?
    if (( status != 1 )); then exit "$status"; fi
fi
python3 - <<'PYTHON'
import ast
import subprocess
from pathlib import Path

blocked = {"sentry_sdk", "statsig", "datadog", "posthog", "mixpanel"}
failed = False
for entry in subprocess.check_output(["git", "ls-files", "-z", "--", "*.py", "scripts/"]).split(b"\0"):
    if not entry:
        continue
    path = Path(entry.decode())
    if (set(path.parts) & {"tests", "test", "testing", "docs"}
            or path.parts[:2] == ("config", "privacy") or path.name.startswith("test_")
            or path.is_symlink() or not path.is_file()):
        continue
    source = path.read_bytes()
    if path.suffix != ".py" and not (source.startswith(b"#!") and b"python" in source.partition(b"\n")[0]):
        continue
    if not any(name.encode() in source for name in blocked):
        continue
    for node in ast.walk(ast.parse(source, filename=str(path))):
        modules = []
        if isinstance(node, ast.Import):
            modules = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            modules = [node.module or ""]
        elif isinstance(node, ast.Call) and node.args and isinstance(node.args[0], ast.Constant):
            if isinstance(node.func, ast.Name) and node.func.id in {"__import__", "import_module"} or (
                    isinstance(node.func, ast.Attribute) and node.func.attr == "import_module"):
                modules = [node.args[0].value]
        for module in modules:
            if isinstance(module, str) and module.split(".")[0] in blocked:
                print(f"{path}:{node.lineno}: {module}")
                failed = True
raise SystemExit(failed)
PYTHON
