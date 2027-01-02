## Objective
VAULT-OFFLOAD-1 R5 protects private memory snapshots.

## Workflow/Session IDs
codex-20270101-143533-sdbhsf
codex-20270101-161636-n2pgzy

## Delegation Decision
Bounded implementation and local regression checks.

## Commands Executed
Ran the Python regression and preflight commands below.

## Validation Evidence
Session codex-20270101-150249-wg5bng checked direct redaction and decompressed archives, including truncated PEM, URL userinfo, provider tokens, Authorization and secret assignments. GC retained nested untracked files and the selected detached checkout.

- `python3 scripts/testing/test-ouros-vault-offload.py` exited 0 with `PASS vault offload`.
- `python3 scripts/governance/ouros-preflight --json` exited 0 with `{"ok": true, "checks": {"activation-manifest": [], "ci-coverage": [], "nix-format": [], "install-order": [], "workflow-groups": [], "evidence": [], "script-headers": []}}`.

Session codex-20270101-151048-cg665g verified nested worktree preservation, rejection of an uncommitted archive and preservation of numeric token counts.

- `python3 scripts/testing/test-ouros-vault-offload.py` exited 0 with `PASS vault offload`.
- `python3 scripts/governance/ouros-preflight --json` exited 0 with `{"ok": true, "checks": {"activation-manifest": [], "ci-coverage": [], "nix-format": [], "install-order": [], "workflow-groups": [], "evidence": [], "script-headers": []}}`.

Session codex-20270101-151720-2eyg3r verified full-line and indented redaction, JSON URLs, numeric counts and the 80,000-character limit of 5.0 seconds.

- `python3 scripts/testing/test-ouros-vault-offload.py` exited 0 with `PASS vault offload`.
- `python3 scripts/governance/ouros-preflight --json` exited 0 with `{"ok": true, "checks": {"activation-manifest": [], "ci-coverage": [], "nix-format": [], "install-order": [], "workflow-groups": [], "evidence": [], "script-headers": []}}`.

Session codex-20270101-152837-f648i6 verified ordinary words, bracketed keys, split separators and multiline values.

- `python3 scripts/testing/test-ouros-vault-offload.py` exited 0 with `88,000-byte PEM scan: 0.018011s` and `PASS vault offload`.
- `python3 scripts/governance/ouros-preflight --json` exited 0 with `{"ok": true, "checks": {"activation-manifest": [], "ci-coverage": [], "nix-format": [], "install-order": [], "workflow-groups": [], "evidence": [], "script-headers": []}}`.

Session codex-20270101-161636-n2pgzy passed the vault regression with an 88,000-byte scan in 0.011883s. PGP and RSA bodies were removed, prose survived, and ambiguous assignments blocked archive creation. Ran `python3 scripts/governance/ouros-preflight --json`.

The Markdown key regression passed. Preflight exited 0 with `{"ok": true, "checks": {"activation-manifest": [], "ci-coverage": [], "nix-format": [], "install-order": [], "workflow-groups": [], "evidence": [], "script-headers": []}}`
Session codex-20270101-163102-338a94 verified bold, italic, underscore and strikethrough keys. Both commands exited 0.

- Vault test output `PASS vault offload`
- Preflight output `{"ok": true, "checks": {"activation-manifest": [], "ci-coverage": [], "nix-format": [], "install-order": [], "workflow-groups": [], "evidence": [], "script-headers": []}}`


Session codex-20270101-163931-3s404l verified six space-separated labels. The scanner previously split names at spaces and retried unbounded emphasis runs. Both wrapper matches now consume at most three characters.

Both commands exited 0.

```text
python3 scripts/testing/test-ouros-vault-offload.py
20,000 * characters in 0.017160s
20,000 ~ characters in 0.022497s
88,000-byte PEM scan: 0.041384s
PASS vault offload
python3 scripts/governance/ouros-preflight --json
{"ok": true, "checks": {"activation-manifest": [], "ci-coverage": [], "nix-format": [], "install-order": [], "workflow-groups": [], "evidence": [], "script-headers": []}}
```

Session codex-20270101-165137-4zd54p verified four multiline rejections and two unchanged URLs. Both commands exited 0.

- `python3 scripts/testing/test-ouros-vault-offload.py` returned `PASS vault offload`.
- `python3 scripts/governance/ouros-preflight --json` returned `{"ok": true, "checks": {"activation-manifest": [], "ci-coverage": [], "nix-format": [], "install-order": [], "workflow-groups": [], "evidence": [], "script-headers": []}}`.

The URL and password variable regression returned `PASS vault offload`. Preflight returned `"ok": true`.

## Rollback Plan
Revert the slice and retain the private vault.

## Residual Risk
Unsupported formats include bare JWTs, `Bearer <token>` without `Authorization:`, `Cookie:`, `curl -u`, Markdown tables, XML `<password>` and netrc.
Pattern matching cannot identify every credential. Timer integration awaits VAULT-OFFLOAD-2.

## Hint Feedback
Check PEM blocks before matching individual keys.
