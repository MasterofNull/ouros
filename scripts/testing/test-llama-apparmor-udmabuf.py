#!/usr/bin/env python3
"""Require a quiet udmabuf deny in the llama-server profile."""
from pathlib import Path
import sys

source = (Path(__file__).resolve().parents[2] / "nix/modules/roles/ai-stack.nix").read_text()
_, start, tail = source.partition("profile ai-llama-cpp ")
profile, end, _ = tail.partition("'';")
if not start or not end or "deny /dev/udmabuf rw," not in map(str.strip, profile.splitlines()):
    sys.exit("FAIL: ai-llama-cpp missing deny /dev/udmabuf rw,")
print("PASS: ai-llama-cpp denies /dev/udmabuf rw")
