# Health spider deep crawl

Both commands exited 0. Host responses were mocked.

```text
python3 scripts/testing/test-health-spider-deep-crawl.py
...
Ran 3 tests in 0.005s
OK

python3 scripts/testing/test-health-spider-loop-regression.py
6 passed, 1 warning in 0.14s
```

The warning concerns deprecated importlib load_module(). Python compilation passed after correcting a malformed newline literal.
