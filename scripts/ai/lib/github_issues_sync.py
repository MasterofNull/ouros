"""Bounded GitHub issue snapshots shared by startup and the dev tracker."""

import json
import os
import shutil
import subprocess
import tempfile
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


def _issues(data: Any, limit: int) -> list[dict[str, Any]]:
    if not isinstance(data, list) or not all(
        isinstance(item, dict) and type(item.get("number")) is int
        and isinstance(item.get("title"), str) for item in data
    ):
        raise ValueError("Invalid issue list")
    return data[:limit]


def _fallback(path: Path, reason: str, limit: int) -> dict[str, Any]:
    result = {"ok": False, "reason": reason, "issues": []}
    try:
        snapshot = json.loads(path.read_text(encoding="utf-8"))
        result.update(issues=_issues(snapshot["issues"], limit),
                      fetched_at=snapshot["fetched_at"], cached=True)
    except (OSError, ValueError, TypeError, KeyError):
        pass
    return result


def fetch_open_github_issues(
    repo_root: Path, limit: int = 25, timeout: float = 8.0
) -> dict[str, Any]:
    path = repo_root / ".agents/state/github-issues-cache.json"
    if os.getenv("OUROS_OFFLINE") == "1":
        return _fallback(path, "offline", limit)
    if not shutil.which("gh"):
        return _fallback(path, "gh_unavailable", limit)
    try:
        output = subprocess.run(
            ["gh", "issue", "list", "--state", "open", "--limit", str(limit),
             "--json", "number,title,labels,url,updatedAt"],
            cwd=repo_root, capture_output=True, stdin=subprocess.DEVNULL,
            timeout=timeout, check=True, env={**os.environ, "GH_PROMPT_DISABLED": "1"},
        )
        issues = _issues(json.loads(output.stdout), limit)
    except (OSError, subprocess.SubprocessError, ValueError):
        return _fallback(path, "gh_error", limit)

    snapshot = {"ok": True, "issues": issues, "fetched_at": datetime.now(UTC).isoformat()}
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=path.parent, mode="w", delete=False) as tmp:
            json.dump(snapshot, tmp)
        os.replace(tmp.name, path)
    except OSError:
        snapshot["cache_written"] = False
    return snapshot


def format_github_issues(snapshot: dict[str, Any]) -> str:
    lines = ["Open GitHub Issues"]
    if snapshot.get("cached"):
        lines.append(f"Cached {snapshot['fetched_at']} ({snapshot['reason']})")
    elif not snapshot["ok"]:
        lines.append(snapshot["reason"])
    elif not snapshot["issues"]:
        lines.append("No open issues.")
    for issue in snapshot["issues"]:
        title = "".join(c if c.isprintable() else " " for c in issue["title"])
        lines.append(f"  #{issue['number']} {title}")
    return "\n".join(lines)
