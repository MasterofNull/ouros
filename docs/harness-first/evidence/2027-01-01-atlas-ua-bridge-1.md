## Objective

Generate System Atlas and Ouros architecture links in the wiki index and governance page.

## Workflow/Session IDs

ATLAS-UA-BRIDGE-1, codex-20270101-154512-tsbela

## Delegation Decision

The delegated slice covers the generator, regression test and CI registration.

## Commands Executed

```sh
python3 -m py_compile scripts/ai/aq-wiki scripts/testing/test-atlas-ua-bridge.py
python3 scripts/testing/test-atlas-ua-bridge.py
python3 scripts/governance/ouros-preflight --json
```

## Validation Evidence

All three commands exited 0. The test used a temporary output directory and a single governance node.

```text
Updated: governance
Atlas bridge OK
{"ok": true, "checks": {"activation-manifest": [], "ci-coverage": [], "nix-format": [], "install-order": [], "workflow-groups": [], "evidence": [], "script-headers": []}}
```

## Rollback Plan

Revert the slice commit and regenerate the wiki with the prior generator.

## Residual Risk

The fixture exercises initialization with a governance node. Production graph coverage depends on the available nodes.

## Hint Feedback

The generator owns the links. The test checks their targets against the checkout.
