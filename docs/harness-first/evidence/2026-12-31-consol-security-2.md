## Objective

Promote bwrap-sandbox, foundation-c-audit, landlock-probe and redteam-drill to ouros-* entry points with aq-* compatibility.

## Workflow/Session IDs

CONSOL-SECURITY-2, codex-20261231-234147-az4p3s.

## Delegation Decision

One headless implementation slice with integration reserved for the orchestrator.

## Commands Executed

Used sed and rg for inspection, Python for migration and py_compile, then ran the six test scripts individually with python3. Ran both governance scripts with bash.

## Validation Evidence

The consolidation test and five existing suites passed. CI retains 111 unique IDs. repo-structure-lint.sh passed. check-script-header-standards.sh exited zero with no targets. Direct checks covered Python headers and trailing whitespace.

## Rollback Plan

Restore the original aq-* implementations, five test paths and CI entry from the parent revision. Archive the new canonical files, regression test and evidence.

## Residual Risk

Compatibility requires sibling canonical files in packaged installations. The delegation test mocks runpy.

## Hint Feedback

Search for split Path components alongside literal paths. Preserve report identifiers and synthetic fixtures.
