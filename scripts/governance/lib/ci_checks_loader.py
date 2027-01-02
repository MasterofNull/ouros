"""Merge CI check declarations and extensions in filename order."""
import json
from pathlib import Path


def load_merged_ci_checks(manifest_path):
    path = Path(manifest_path)
    manifest = json.loads(path.read_text())
    checks = manifest["checks"]
    index = {}
    for check in checks:
        if check["id"] in index:
            raise ValueError(f"duplicate check id: {check['id']}")
        index[check["id"]] = check
    for file in sorted((path.parent / "ci-checks.d").glob("*.json")):
        fragment = json.loads(file.read_text())
        if not isinstance(fragment, dict) or fragment.keys() - {"checks", "append_checks"}:
            raise ValueError(f"{file}: invalid fragment keys")
        additions = fragment.get("checks", [])
        if not isinstance(additions, list):
            raise ValueError(f"{file}: expected checks list")
        for check in additions:
            if check["id"] in index:
                raise ValueError(f"{file}: duplicate check id: {check['id']}")
            checks.append(check)
            index[check["id"]] = check
        for target, fields in fragment.get("append_checks", {}).items():
            if target not in index:
                raise ValueError(f"{file}: unknown append_checks target: {target}")
            if not isinstance(fields, dict) or fields.keys() - {"tests", "paths"}:
                raise ValueError(f"{file}: invalid append fields")
            for key, values in fields.items():
                if not isinstance(values, list) or not all(isinstance(v, str) for v in values):
                    raise ValueError(f"{file}: expected string list for {key}")
                existing = index[target].get(key, [])
                index[target][key] = list(dict.fromkeys(existing + values))
    return manifest
