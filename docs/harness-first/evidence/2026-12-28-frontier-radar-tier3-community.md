# Frontier Radar v2.2.0

Tier 3 requires three title words and two keyword matches. The runtime test reports synthetic prompt failures while verifying state persistence.

```text
$ python3 scripts/testing/test-radar-ingest.py
Scanning 1 radar sources across 5 engineering domains...
  • llama: scanned 1 items (found 1 high-signal)

Deep sweep finished: 1 newly ingested items.
    - [305625663554f8f155fe70de140539f2697962c142e944dca1c16edb23653918] [runtime] Linux kernel regression... (signals: kernel)
PASS: v2.2.0 schema, 10/64/8 active sources, trust weights, noise and review policy
PASS: aq-radar-ingest lifecycle (list, discover, persistence) verified
ALL RADAR INGEST TESTS PASSED
exit 0
$ python3 scripts/governance/check-python-types.py scripts/ai/aq-radar-ingest scripts/testing/test-radar-ingest.py
usage: check-python-types.py [-h] (--staged | --all | --write-baseline)
                             [--allow-growth]
check-python-types.py: error: one of the arguments --staged --all --write-baseline is required
exit 2
$ python3 -m py_compile scripts/ai/aq-radar-ingest scripts/testing/test-radar-ingest.py
exit 0
$ python3 scripts/governance/check-python-types.py --staged
PASS: python type/lint gate, 1 files, {'basedpyright': 0, 'ruff': 0} within baseline
exit 0
$ python3 scripts/testing/test-runtime-state-out-of-tracked-config.py
  FAIL  route_search_synthesis               | NixOS conflicting module option fix           | 1ms
         ↳ expect_any: none of ['lib.mkForce', 'priority', 'conflicting', 'remove', 'one module'] found
  FAIL  route_search_synthesis               | AMD CPU governor selection                    | 1ms
         ↳ expect_any: none of ['schedutil', 'built-in', 'builtin', 'AMD', 'cpuFreqGovernor'] found
  FAIL  route_search_synthesis               | ROCm AMD GPU NixOS config                     | 1ms
         ↳ expect_any: none of ['ROCm', 'rocm', 'opengl', 'amdgpu', 'hardware', 'ppfeaturemask'] found

  Eval state updated: /tmp/tmpdk9a07pv/p/eval-state.json

────────────────────────────────────────────────────────────
  Prompt                                   Score  Pass/Total
  ────────────────────────────────────── ───────  ──────────
  route_search_synthesis                   0.0%  0/3  ░░░░░░░░░░

  Overall: 0.0% across 1 completed prompts evaluated
PASS: aq-prompt-eval leaves registry.yaml untouched, writes eval-state.json, aq-report merges it
PASS: aq-radar-ingest keeps updated_at in the state file, not the tracked registry
ALL RUNTIME-STATE TESTS PASSED
exit 0
```

## Review fixes

```text
$ python3 scripts/testing/test-radar-ingest.py
Scanning 1 radar sources across 5 engineering domains...
  • llama: scanned 1 items (found 1 high-signal)

Deep sweep finished: 1 newly ingested items.
    - [305625663554f8f1] [runtime] Linux kernel regression... (signals: kernel)
Scanning 1 radar sources across 5 engineering domains...
  • llama: scanned 2 items (found 2 high-signal)

Deep sweep finished: 2 newly ingested items.
    - [233bd12503fcfe33] [runtime] Linux kernel regression... (signals: kernel)
    - [82014d1ed63e4784] [runtime] Linux kernel regression... (signals: kernel)
PASS: v2.2.0 schema, 10/64/8 active sources, trust weights, noise and review policy
PASS: aq-radar-ingest lifecycle (list, discover, persistence) verified
ALL RADAR INGEST TESTS PASSED
$ python3 scripts/governance/check-python-types.py --staged
PASS: python type/lint gate, 1 files, {'basedpyright': 0, 'ruff': 0} within baseline
$ python3 -m py_compile scripts/ai/aq-radar-ingest scripts/testing/test-radar-ingest.py
```
