# Ouros README Branding, Hero Banner & Data Visualizations

## Pre-Fix Failure Evidence (against `origin/main` `f2f467e44`)

Command:
```bash
tmpbase=$(mktemp -d) && git archive origin/main -- README.md docs/INSTALL.md docs/CLEAN-SETUP.md docs/QUICK_START.md docs/CONFIGURATION-REFERENCE.md assets/branding/ouros/ouros-emblem-256.png assets/readme/ | tar -x -C "$tmpbase"
python3 -c 'import pathlib, sys; p = pathlib.Path("scripts/testing/test-ouros-frontdoor-docs.py").read_text().replace("Path(__file__).resolve().parents[2]", f"Path({sys.argv[1]!r})"); exec(compile(p, "scripts/testing/test-ouros-frontdoor-docs.py", "exec"), {"__name__": "__main__"})' "$tmpbase"
```

Output:
```text
Traceback (most recent call last):
  File "scripts/testing/test-ouros-frontdoor-docs.py", line 54, in <module>
    main()
    ~~~~^^
  File "scripts/testing/test-ouros-frontdoor-docs.py", line 40, in main
    assert vis in readme, f"README.md missing visual {vis!r}"
           ^^^^^^^^^^^^^
AssertionError: README.md missing visual 'assets/branding/ouros/ouros-emblem-256.png'
```

## Post-Fix Validation Evidence

```text
$ python3 scripts/testing/test-ouros-frontdoor-docs.py
PASS README.md
PASS docs/INSTALL.md
PASS docs/CLEAN-SETUP.md
PASS docs/QUICK_START.md
PASS docs/CONFIGURATION-REFERENCE.md

$ ruff check scripts/testing/test-ouros-frontdoor-docs.py
All checks passed!

$ basedpyright scripts/testing/test-ouros-frontdoor-docs.py
0 errors, 0 warnings, 0 notes
```
