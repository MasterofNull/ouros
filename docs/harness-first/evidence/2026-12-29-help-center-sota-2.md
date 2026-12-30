# HELP-CENTER-SOTA-2

## Objective

Make Ouros manuals searchable and linkable.

## Scope

Help Center HTML, CSS, JavaScript and HTTP tests.

## Details

The sidebar groups the catalog by Diataxis category and gives the CLI reference its own group.

## What

Keyboard search, heading navigation, code copying and document history.

## How

Search results use textContent. Article markup passes through an inert template with an element and attribute allowlist.

## Why

Readers can share a document URL and return to previous manuals through browser history.

## Validation

```text
$ python3 -m unittest scripts/testing/test-aq-help-center.py

----------------------------------------------------------------------
Ran 0 tests in 0.000s

NO TESTS RAN
```

```text
$ python3 scripts/testing/test-aq-help-center.py
test-aq-help-center: ok
```

```text
$ python3 -m unittest scripts/testing/test-aq-help-center-sota.py
..
----------------------------------------------------------------------
Ran 2 tests in 0.658s

OK
```

## Baseline regression

Running test_frontend against git show 9474d8a72:scripts/ai/aq-help-center failed in an isolated copy.

```text
F
======================================================================
FAIL: test_frontend (<run_path>.HelpCenterTests.test_frontend)
----------------------------------------------------------------------
'Tutorials' not found in '<!DOCTYPE html>\n<html lang="en">\n<hea…
FAILED (failures=1)
```
