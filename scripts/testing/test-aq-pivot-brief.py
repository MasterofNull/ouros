#!/usr/bin/env python3
"""Purpose: Verify aq-pivot-brief CLI behavior."""
import json
import socket
import subprocess
import tempfile
from pathlib import Path


def run(*options):
    cli = Path(__file__).resolve().parents[1] / "ai/aq-pivot-brief"
    return subprocess.check_output([cli, "--slice", "demo", "--error", "test error",
                                    *options], text=True, timeout=3)


with tempfile.TemporaryDirectory() as directory:
    ledger = Path(directory) / "disproved.jsonl"
    record = {"hypothesis": "stale cache"}
    ledger.write_text(json.dumps(record) + "\n")
    card = json.loads(run("--offline", "--json", "--ledger", ledger))
    assert card["disproved_hypotheses"] == [record]
    assert card["prior_memory_hits"] == []
    assert len(card["pivot_steps"]) == 6
    ledger.write_text((json.dumps(record) + "\n") * 200)
    text = run("--offline", "--ledger", ledger)
    assert len(text) <= 2500 and "Verify live" in text
    with socket.socket() as endpoint:
        endpoint.bind(("127.0.0.1", 0))
        url = f"http://127.0.0.1:{endpoint.getsockname()[1]}"
        card = json.loads(run("--memory-url", url, "--json", "--ledger", ledger))
        assert card["prior_memory_hits"] == []
        assert card["disproved_hypotheses"][0] == record
print("pivot brief checks passed")
