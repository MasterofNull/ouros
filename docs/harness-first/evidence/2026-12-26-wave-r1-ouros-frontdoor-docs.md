# Wave R1: Ouros Front-Door README & Top-Level User Docs Branding Refresh

## Pre-Fix Failure Evidence (against `origin/main` `6e0789ec7`)

Command:
```bash
tmpbase=$(mktemp -d) && git archive origin/main -- README.md docs/INSTALL.md docs/CLEAN-SETUP.md docs/QUICK_START.md docs/CONFIGURATION-REFERENCE.md | tar -x -C "$tmpbase"
python3 -c 'import pathlib, sys; p = pathlib.Path("scripts/testing/test-ouros-frontdoor-docs.py").read_text().replace("Path(__file__).resolve().parents[2]", f"Path({sys.argv[1]!r})"); exec(compile(p, "scripts/testing/test-ouros-frontdoor-docs.py", "exec"), {"__name__": "__main__"})' "$tmpbase"
```

Output:
```text
Traceback (most recent call last):
  File "scripts/testing/test-ouros-frontdoor-docs.py", line 37, in <module>
    main()
    ~~~~^^
  File "scripts/testing/test-ouros-frontdoor-docs.py", line 27, in main
    assert required in readme, f"README.md missing {required!r}"
           ^^^^^^^^^^^^^^^^^^
AssertionError: README.md missing 'ouros status'
```

## Post-Fix Validation Evidence

```text
$ python3 scripts/testing/test-ouros-frontdoor-docs.py
PASS README.md
PASS docs/INSTALL.md
PASS docs/CLEAN-SETUP.md
PASS docs/QUICK_START.md
PASS docs/CONFIGURATION-REFERENCE.md

$ python3 scripts/testing/test-ci-checks-manifest.py
PASS test_changed_selection
PASS test_ci_true_missing_tool_fails
PASS test_coverage
PASS test_coverage_missing_paths
PASS test_diff_failure_runs_all
PASS test_missing_tool_warns_and_fail_exits_nonzero
PASS test_no_duplicate_json_keys
PASS test_only_unknown_fails
PASS test_schema

$ ruff check scripts/testing/test-ouros-frontdoor-docs.py
All checks passed!

$ basedpyright scripts/testing/test-ouros-frontdoor-docs.py
0 errors, 0 warnings, 0 notes
```
