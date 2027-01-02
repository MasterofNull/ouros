# FRONTIER-KV-SLOT-SAVE-1

## Objective

Configure llama.cpp KV slot storage and socket timeout, and verify dashboard read access.
## Workflow/Session IDs

FRONTIER-KV-SLOT-SAVE-1, codex-20270101-031236-gyfy33

## Delegation Decision

The orchestrator delegated the evidence correction to Codex.

## Commands Executed

18 tests run across four suites.

- dashboard-safe-osi-layered (7)
- top10 (5)
- llama-moe-mtp-config (2)
- frontier-kv-slot-save (4)

`python3 scripts/testing/test-frontier-kv-slot-save.py`

## Rollback Plan

Revert the feature commit and redeploy the previous configuration.

## Residual Risk

Live slot persistence requires runtime verification.

## Hint Feedback

The PR evidence gate reports the first missing heading.

## Validation Evidence

Static source checks cover the 300-second timeout, dashboard environment and AppArmor rules. Live switch, effective server arguments and slot persistence remain pending.

Pre-fix on origin/main (40b6ec50a) using the revised test via stdin

```text
FFFFF
======================================================================
FAIL: test_dashboard (__main__.SlotSave.test_dashboard)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "<stdin>", line 45, in test_dashboard
AssertionError: False is not true : Dashboard cache directory must follow slotSavePath

======================================================================
FAIL: test_options (__main__.SlotSave.test_options)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "<stdin>", line 16, in test_options
AssertionError: 'default = "/var/lib/llama-cpp/kv-cache";' not found in ''

======================================================================
FAIL: test_profile_timeout (__main__.SlotSave.test_profile_timeout) (path='nix/modules/profiles/ai-dev.nix')
----------------------------------------------------------------------
Traceback (most recent call last):
  File "<stdin>", line 38, in test_profile_timeout
AssertionError: '"--timeout"' unexpectedly found in 'lib.mkDefault [\n        "--timeout"\n        "3600"\n        "--parallel"\n        "2"\n        "--batch-size"\n        "512"\n        "--ubatch-size"\n        "256"\n        "--threads"\n        "8"\n        "--threads-batch"\n        "8"\n      '

======================================================================
FAIL: test_profile_timeout (__main__.SlotSave.test_profile_timeout) (path='nix/hosts/hyperd/facts.nix')
----------------------------------------------------------------------
Traceback (most recent call last):
  File "<stdin>", line 38, in test_profile_timeout
AssertionError: '"--timeout"' unexpectedly found in '[\n        # Qwen3.6-35B on this CPU needs up to 5 minutes for large prompts.\n        "--timeout"\n        "3600"\n        # 27GB RAM: one slot gets full 8192 ctx; SWB_LOCAL_CONCURRENCY=1.\n        # Phase 176: was "2" — halved context to 4096 per slot, causing\n        # agent context overflow on multi-tool tasks (4250 > 4096).\n        "--parallel"\n        "1"\n        "--batch-size"\n        "512"\n        "--ubatch-size"\n        "256"\n        "--threads"\n        "8"\n        "--threads-batch"\n        "8"\n        # flash-attn is now enabled via ai-stack.nix kvCacheType block\n        # (Phase 66.1: q8_0 KV cache requires --flash-attn)\n        "--jinja"\n      '

======================================================================
FAIL: test_wiring (__main__.SlotSave.test_wiring)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "<stdin>", line 28, in test_wiring
AssertionError: False is not true : d ${llamaKvCacheRoot} 0750 llama llama -

----------------------------------------------------------------------
Ran 4 tests in 0.001s

FAILED (failures=5)
```

Post-fix

scripts/testing/test-dashboard-safe-osi-layered.py

```text
----------------------------------------------------------------------
Ran 7 tests in 0.054s

OK
```

scripts/testing/test-top10-inference-research.py

```text
----------------------------------------------------------------------
Ran 5 tests in 12.339s

OK
```

scripts/testing/test-llama-moe-mtp-config.py

```text
----------------------------------------------------------------------
Ran 2 tests in 32.229s

OK
```

scripts/testing/test-frontier-kv-slot-save.py

```text
....
----------------------------------------------------------------------
Ran 4 tests in 0.004s

OK
```

Live validation will verify headroom for the 300-second timeout on long prompts.

Live verification of dashboard read access is pending the host switch.
