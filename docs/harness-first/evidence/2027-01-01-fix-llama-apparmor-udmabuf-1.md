## Workflow/Session IDs

FIX-LLAMA-APPARMOR-UDMABUF-1 (codex-20270101-034443-e4w8wn)

## Delegation Decision

Delegated evidence validation and amendment to Codex.

## Commands Executed

`bash scripts/testing/check-harness-first-static-gates.sh`

`python3 scripts/testing/test-llama-apparmor-udmabuf.py`

## Objective

Quiet the unnecessary host DMA-BUF probe.

## Details

Alert attn-2d99f916d1da4c7c recorded eight denied opens of /dev/udmabuf by llama-server.

## What

Explicitly deny read and write access in ai-llama-cpp.

## How

Register a profile-scoped regression in tests-aq.

## Why

Mesa/RADV probes this device. The explicit deny suppresses routine audit noise while preserving confinement.

## Validation Evidence

Before (exit 1)

```
FAIL: ai-llama-cpp missing deny /dev/udmabuf rw,
```

After (exit 0)

```
PASS: ai-llama-cpp denies /dev/udmabuf rw
```

## Evidence

The test checks the exact rule within the Nix profile.

## Rollback Plan

Revert the slice to restore implicit denial.

## Residual Risk

Host activation and audit verification remain pending.

## Hint Feedback

Check required evidence headings before submitting.
