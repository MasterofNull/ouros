#!/usr/bin/env python3
"""Persist consecutive failures and lifetime token usage per RSI incident."""
import fcntl
import json
import os
from pathlib import Path
import tempfile


def delegate_outcome(status, refunded=False):
    if refunded and status == "rsi_failed":
        return "attempt"
    return "success" if status == "rsi_awaiting_validation" else "failure"


def check_and_record(incident_id, tokens_used=0, outcome="attempt", state_path=None,
                     max_attempts=2, max_tokens=150000, *, reset=False):
    """Check admission on attempt and count failures on completion."""
    if not reset:
        max_attempts = int(os.getenv("OUROS_RSI_MAX_ATTEMPTS", max_attempts))
        max_tokens = int(os.getenv("OUROS_RSI_MAX_TOKENS_PER_INCIDENT", max_tokens))
    if (not incident_id or type(tokens_used) is not int or tokens_used < 0
            or max_attempts < 1 or max_tokens < 0
            or outcome not in ("attempt", "failure", "failed", "success")):
        raise ValueError("Invalid incident accounting input")
    incidents = os.getenv("PRSI_INCIDENTS_FILE")
    root = Path(os.getenv("RSI_RUNTIME_DIR") or os.getenv("RSI_STATE_DIR") or
                (Path(incidents).parent if incidents else tempfile.gettempdir()))
    path = Path(state_path) if state_path else root / "rsi-circuit-breaker.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.with_suffix(path.suffix + ".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        try:
            state = json.loads(path.read_text())
        except FileNotFoundError:
            state = {}
        if reset:
            state.pop(incident_id, None)
        record = state.get(incident_id, {"attempts": 0, "tokens_total": 0})
        if any(type(record[k]) is not int or record[k] < 0 for k in ("attempts", "tokens_total")):
            raise ValueError("Invalid incident counters")
        if outcome == "success":
            record["attempts"] = 0
        elif outcome in ("failure", "failed"):
            record["attempts"] += 1
        record["tokens_total"] += tokens_used
        if reset or outcome != "attempt" or tokens_used:
            state[incident_id] = record
            with tempfile.NamedTemporaryFile(dir=path.parent, mode="w", delete=False) as output:
                json.dump(state, output)
            os.replace(output.name, path)
        reason = "allowed"
        if record["tokens_total"] > max_tokens:
            reason = "token_budget_exceeded"
        elif record["attempts"] >= max_attempts:
            reason = "max_attempts_exceeded"
        return dict(record, allowed=reason == "allowed", circuit_open=reason != "allowed", reason=reason)


def reset_circuit(incident_id, state_dir=None):
    path = None if state_dir is None else Path(state_dir) / "rsi-circuit-breaker.json"
    return check_and_record(incident_id, state_path=path, reset=True)
