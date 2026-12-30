#!/usr/bin/env python3
"""Keep a per-slice history of failed hypotheses."""

import fcntl
import json
from collections import deque
from datetime import datetime, timezone
from pathlib import Path

_FIELDS = ("ts", "head_sha", "gate", "hypothesis", "failure_signal", "lane")


def _tail(stream, limit):
    entries = deque(maxlen=limit)
    for line in stream:
        try:
            entry = json.loads(line)
        except (ValueError, RecursionError):
            continue
        if isinstance(entry, dict) and all(isinstance(entry.get(k), str) for k in _FIELDS):
            entries.append(entry)
    return list(entries)


def record_disproved(ledger_path: Path, *, head_sha: str, gate: str,
                     hypothesis: str, failure_signal: str, lane: str = "") -> dict:
    ledger_path.parent.mkdir(parents=True, exist_ok=True)
    with ledger_path.open("a+b") as stream:
        fcntl.flock(stream, fcntl.LOCK_EX)
        stream.seek(0)
        latest = _tail(stream, 1)
        if latest:
            last = latest[0]
            if (last["gate"], last["failure_signal"], last["hypothesis"]) == (
                gate, failure_signal, hypothesis
            ):
                return last
        record = dict(ts=datetime.now(timezone.utc).isoformat(), head_sha=head_sha,
                      gate=gate, hypothesis=hypothesis, failure_signal=failure_signal, lane=lane)
        end = stream.tell()
        if end:
            stream.seek(-1, 2)
        prefix = b"\n" if end and stream.read(1) != b"\n" else b""
        stream.write(prefix + json.dumps(record).encode() + b"\n")
        return record


def load_disproved(ledger_path: Path, limit: int = 10) -> list[dict]:
    if limit <= 0:
        return []
    try:
        with ledger_path.open("rb") as stream:
            fcntl.flock(stream, fcntl.LOCK_SH)
            return _tail(stream, limit)
    except FileNotFoundError:
        return []


def render_disproved_summary(ledger_path: Path, limit: int = 5, max_chars: int = 800) -> str:
    bullets = []
    for entry in reversed(load_disproved(ledger_path, limit)):
        line = f"- {entry['gate']}: {entry['hypothesis']} ({entry['failure_signal']})"
        bullets.append(" ".join(line.split()))
    return "\n".join(bullets)[:max(0, max_chars)]
