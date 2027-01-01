## Objective

Share dark tokens and keyboard navigation across both centers.

## Scope

Command Center filters visible controls. Help Center uses its search dialog and serves both assets locally.

## Verification

Both Python checks exited 0. test-ux-design-tokens.py verified shared assets, both handler responses and dashboard hotkeys. test-aq-help-center-sota.py passed two tests. Node syntax, Python compilation and both governance scripts passed.

## Findings

Dialog keystrokes reached global shortcuts. The frontend test expected inline shortcut code.

## Changes

The palette stops propagation and dashboard shortcuts check for open dialogs. Removed unused helpers and duplicate CI path.

## CI

111 unique check IDs with zero duplicates.

## Limitations

The hotkey test uses a simulated document. Browser interaction remains unverified.

## Rollback

Revert the slice together to restore the previous keyboard behavior and asset references.
