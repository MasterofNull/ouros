"""Public discovery metadata for Ouros agent lanes."""

import os

from fastapi import APIRouter

router = APIRouter()
LANES = (
    ("codex", "implementer", "worktree"),
    ("gemini", "researcher", "read-only-plan"),
    ("claude", "orchestrator", "worktree"),
    ("local-qwen", "reviewer", "local-resident"),
)


@router.get("/api/a2a/agents")
def agents() -> dict[str, list[dict[str, str]]]:
    result: list[dict[str, str]] = []
    for name, role, isolation in LANES:
        key = f"OUROS_{name.upper().replace('-', '_')}_AVAILABLE"
        flag = os.getenv(key, "").strip().lower()
        status = {"1": "available", "0": "unavailable"}.get(flag, "unknown")
        result.append({"name": name, "role": role, "isolation": isolation, "status": status})
    return {"agents": result}


@router.get("/.well-known/agent.json")
def agent_card() -> dict[str, object]:
    return {
        "name": "Ouros",
        "description": "Discover Ouros agent roles, isolation and configured availability.",
        "version": "0.2.0",
        "capabilities": {"streaming": False, "pushNotifications": False},
        "skills": [
            {
                "id": "discovery",
                "name": "Agent discovery",
                "description": "List registered agent lanes.",
                "tags": ["discovery"],
            }
        ],
        "authentication": {"schemes": []},
        "defaultInputModes": ["application/json"],
        "defaultOutputModes": ["application/json"],
        **agents(),
    }
