"""Public discovery metadata for the local Ouros tools."""

import os

HTTP_TOOLS = {
    "health": "/api/health",
    "grade": "/api/grade",
    "approval-inbox": "/api/approval-inbox",
    "active-defense": "/api/security/active-defense",
    "security-audit": "/api/security/audit",
    "runtime-summary": "/api/aistack/advanced/runtime-summary",
}
CLI_TOOLS = {
    "ouros.cli.grade": ("ouros-grade --json", "Read behavioral system grades"),
    "ouros.cli.alerts": ("ouros-alerts", "List pending health and attention alerts"),
    "ouros.cli.vm.verify": (
        "scripts/system/ouros-vm verify --dry-run --include-host-tests",
        "Plan ephemeral VM verification with host tests",
    ),
    "ouros.cli.release.attest": ("ouros-release-attest", "Generate release attestation"),
    "ouros.cli.sterility": (
        "scripts/governance/check-release-sterility.sh --json",
        "Check AAA release sterility",
    ),
}


def local_url():
    port = int(os.getenv("DASHBOARD_API_PORT", "8889"))
    return f"http://127.0.0.1:{port}"


def manual(base_url, paths=None):
    tools = []
    for name, path in HTTP_TOOLS.items():
        if paths is not None and "get" not in paths.get(path, {}):
            continue
        tools.append(
            {
                "name": name,
                "tags": ["http"],
                "description": f"Read {path}",
                "inputs": {"type": "object", "properties": {}, "required": []},
                "tool_call_template": {
                    "call_template_type": "http",
                    "http_method": "GET",
                    "url": base_url.rstrip("/") + path,
                },
            }
        )
    for name, (command, description) in CLI_TOOLS.items():
        tools.append(
            {
                "name": name,
                "tags": ["cli"],
                "description": description,
                "inputs": {"type": "object", "properties": {}, "required": []},
                "tool_call_template": {
                    "call_template_type": "cli",
                    "commands": [{"command": command, "append_to_final_output": True}],
                    "env_vars": {},
                },
            }
        )
    return {
        "manual_version": "1.0.0",
        "utcp_version": "1.1.0",
        "name": "ouros-ai-dev",
        "tools": tools,
    }


# The standalone exporter loads this file without importing the dashboard.
if __name__ != "__main__":
    from fastapi import APIRouter, Request

    router = APIRouter()

    @router.get("/.well-known/utcp.json")
    def discover(request: Request):
        return manual(local_url(), request.app.openapi()["paths"])
