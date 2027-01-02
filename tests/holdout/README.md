# StrongDM Dark Factory holdouts

Exclude tests/holdout/ scenarios from implementer delegation briefs. Only verifier, CI and VM lanes execute them. Keep expected outcomes independent of implementation changes.

Run scripts/testing/ouros-holdout-verify with --list, --dry-run or --live. Add --json for structured results. Override DASHBOARD_URL and HELP_CENTER_URL with --dashboard-url and --help-center-url. Search must return results for ouros with id, title, and category on every item. CI runs test-ouros-holdout-verify.py. Run --live manually or post-switch. Netwatch uses dashboard HTTP endpoints.
