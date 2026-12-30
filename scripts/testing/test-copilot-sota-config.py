#!/usr/bin/env python3
"""Check Copilot role, workflow and opt-in package contracts."""

import subprocess
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
GITHUB = ROOT / ".github"


def main() -> None:
    for key, glob in {
        "nix": "nix/**/*.nix",
        "rust": "crates/**/*.rs",
        "python": "{scripts,ai-stack,dashboard}/**/*.py",
        "formal": "formal/**/*.lean",
        "governance": "{scripts/governance,.github}/**",
    }.items():
        data = (GITHUB / "instructions" / f"{key}.instructions.md").read_bytes()
        assert len(data) < 2000
        assert data.startswith(f'---\napplyTo: "{glob}"\n---\n'.encode())

    for role in ("cve-remediator", "reviewer", "hygiene-sweeper"):
        name = f"ouros-{role}"
        text = (GITHUB / "agents" / f"{name}.agent.md").read_text()
        assert text.startswith("---\n")
        header, body = text[4:].split("\n---\n", 1)
        agent = yaml.safe_load(header)
        assert agent["name"] == name and agent["description"].strip() and body.strip()
        if role == "reviewer":
            assert agent["tools"] == ["read", "search"]

    workflow = yaml.safe_load((GITHUB / "workflows/copilot-setup-steps.yml").read_text())
    assert workflow["name"] == "Copilot Setup Steps"
    assert workflow[True] == "workflow_dispatch"  # PyYAML resolves on as a boolean.
    job = workflow["jobs"]["copilot-setup-steps"]
    assert job["runs-on"] == "ubuntu-latest"
    assert job["permissions"] == {"contents": "read"}
    assert job["steps"][0]["uses"].startswith("actions/checkout@")
    for tool in ("python3", "ruff", "shellcheck"):
        assert f"{tool} --version" in job["steps"][1]["run"]

    services = ROOT / "nix/modules/services"
    module = services / "copilot-cli.nix"
    source = module.read_text()
    assert "options.mySystem.ai.copilot.enable = lib.mkEnableOption" in source
    assert "lib.mkIf config.mySystem.ai.copilot.enable" in source
    assert "pkgs.github-copilot-cli" in source
    assert "pkgs.copilot-language-server" in source
    assert "./copilot-cli.nix" in (services / "default.nix").read_text()
    subprocess.run(["nix-instantiate", "--parse", module], check=True, stdout=subprocess.DEVNULL)
    print("Copilot configuration checks passed")


if __name__ == "__main__":
    main()
