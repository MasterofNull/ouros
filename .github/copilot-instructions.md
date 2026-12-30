# Ouros instructions for GitHub Copilot

Apply these rules to Code Review, Autofix and Draft PRs. Flag violations with file and line references. Keep fixes scoped to the reported defect. Describe the cause, change and actual verification results in draft PRs.

- Rule 13 requires declarative NixOS changes. Put persistent fixes in Nix modules and validate activation. Avoid runtime permission or configuration patches.
- Rule 12 requires a timestamped archive under `.agent/archive/` for retired files and directories. Never delete them.
- Use `nix/modules/core/options.nix` as the port source of truth. Read service settings from configuration or environment variables.
- Keep all code, examples, logs and PR text free of personal usernames, personal paths and credentials. Use repository-relative paths and run the sterility guard.
- Require zero errors from `ruff check` and `basedpyright` on Python changes. Run `nix fmt` on edited `.nix` files.
- Require independent cross-model review of the exact revision before acceptance. Report pending checks and review honestly.
