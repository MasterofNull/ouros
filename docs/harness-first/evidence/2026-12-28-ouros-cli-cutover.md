# Evidence: `ouros-workspace --help` Branding Polish

## Objective
Update `scripts/ai/aq-workspace --help` output from legacy `AQ-OS SOTA Agentic Workspace` / `aq-workspace` to `Ouros Agentic Workspace` / `ouros-workspace` and align `scripts/testing/test-aq-workspace.py` + `scripts/testing/test-ouros-cli-cutover.py`.

## Verification
- `python3 scripts/testing/test-aq-workspace.py`: PASS
- `python3 scripts/testing/test-ouros-cli-cutover.py`: PASS (1/1 OK; asserts `Ouros`, `ouros-workspace`, and absence of `AQ-OS SOTA Agentic Workspace`)
- `bash -n scripts/ai/aq-workspace`: exit 0
