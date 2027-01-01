#!/usr/bin/env python3
"""aq-active-defense-monitor — Automated honeypot, honey-token & CrowdSec watcher.

Polls live active-defense sensors:
  1. endlessh-go SSH tarpit Prometheus metrics (loopback :9228/metrics)
  2. Kernel auditd canary vault trips (-k aq_canary_trip on /var/lib/aq-canary)
  3. CrowdSec active decisions (cscli decisions list -o json)

Persists state to /var/lib/aq-active-defense/state.json, publishes a world-readable
dashboard snapshot at /var/lib/aq-active-defense/status.json, and AUTOMATICALLY
pushes alerts into the Attention Queue (aq-alerts) whenever new tarpit traps,
canary vault trips, or CrowdSec bans occur.
"""
from __future__ import annotations

import argparse
import http.client
import ipaddress
import json
import os
import re
import subprocess
import sys
import urllib.parse
from contextlib import suppress
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

REPO_ROOT = Path(os.environ.get("AQ_REPO_ROOT") or Path(__file__).resolve().parents[2])
STATE_DIR = Path(os.environ.get("AQ_ACTIVE_DEFENSE_STATE_DIR", "/var/lib/aq-active-defense"))
STATE_FILE = STATE_DIR / "state.json"
STATUS_FILE = STATE_DIR / "status.json"
METRICS_URL = os.environ.get("AQ_TARPIT_METRICS_URL", "http://127.0.0.1:9228/metrics")
CANARY_DIR = Path(os.environ.get("AQ_CANARY_DIR", "/var/lib/aq-canary"))


def _now_iso() -> str:
    return datetime.now(UTC).isoformat()


def _scrape_tarpit() -> dict[str, Any]:
    out: dict[str, Any] = {
        "reachable": False,
        "metrics_url": METRICS_URL,
        "open_clients": 0,
        "total_connections": 0,
        "external_connections": 0,
        "loopback_probes": 0,
        "external_ips": {},
        "external_trapped_seconds": {},
        "trapped_seconds_total": 0.0,
    }
    try:
        p = urllib.parse.urlparse(METRICS_URL)
        host = (p.hostname or "").strip().lower()
        if p.scheme != "http" or host not in ("127.0.0.1", "localhost", "::1"):
            return out
        conn = http.client.HTTPConnection(host, p.port or 9228, timeout=2.0)
        try:
            conn.request("GET", p.path or "/metrics")
            resp = conn.getresponse()
            body = resp.read(65536).decode("utf-8", errors="replace")
            if resp.status != 200:
                return out
            out["reachable"] = True
            totals: dict[str, float] = {}
            samples: dict[str, float] = {}
            for ln in body.splitlines():
                match = re.fullmatch(r"endlessh_(\w+)(?:\{(.*)\})?\s+(\S+)(?:\s+\d+)?", ln.strip())
                if not match:
                    continue
                name, labels, value = match.groups()
                try:
                    val = float(value)
                    if not 0 <= val < float("inf"):
                        continue
                    if name.endswith("_total"):
                        totals[name] = totals.get(name, 0) + val
                        continue
                    samples[name] = samples.get(name, 0) + val
                    source = re.search(r'(?:^|,)\s*ip="([^"]+)"', labels or "")
                    if not source:
                        continue
                    address = ipaddress.ip_address(source[1])
                except ValueError:
                    continue
                if address.is_loopback:
                    if name == "client_open_count":
                        out["loopback_probes"] += int(val)
                    continue
                ip = str(address)
                if name == "client_open_count":
                    counts = out["external_ips"]
                    counts[ip] = counts.get(ip, 0) + int(val)
                elif name == "client_trapped_time_seconds":
                    seconds = out["external_trapped_seconds"]
                    seconds[ip] = seconds.get(ip, 0) + val
            out["external_connections"] = sum(out["external_ips"].values())
            opens = totals.get("client_open_count_total", samples.get("client_open_count", 0))
            closed = totals.get("client_closed_count_total", samples.get("client_closed_count", 0))
            trapped = totals.get("trapped_time_seconds_total", samples.get("client_trapped_time_seconds", 0))
            out["total_connections"] = int(opens)
            out["open_clients"] = max(0, int(opens - closed))
            out["trapped_seconds_total"] = round(trapped, 2)
        finally:
            conn.close()
    except Exception as exc:
        print(f"[active-defense-monitor] {exc}", file=sys.stderr)
    return out


def _read_canary_trips() -> dict[str, Any]:
    audit_active = False
    try:
        r = subprocess.run(["systemctl", "is-active", "auditd.service"], capture_output=True, text=True, timeout=3, check=False)
        audit_active = r.stdout.strip() == "active"
    except Exception as exc:
        print(f"[active-defense-monitor] {exc}", file=sys.stderr)

    decoys: list[str] = []
    vault_present = CANARY_DIR.is_dir()
    if vault_present:
        try:
            decoys = sorted(p.name for p in CANARY_DIR.iterdir() if p.is_file())
        except PermissionError:
            decoys = ["<root-only-0750>"]

    event_ids: list[str] = []
    seen: set[str] = set()
    trips = 0
    latest: dict[str, str] | None = None
    try:
        r = subprocess.run(["ausearch", "-k", "aq_canary_trip", "-ts", "recent", "--raw"], capture_output=True, text=True, timeout=5, check=False)
        if r.returncode == 0 and r.stdout.strip():
            # Count distinct audit event IDs (msg=audit(ts:serial))
            last_line = ""
            for ln in r.stdout.splitlines():
                m = re.search(r"msg=audit\(([^)]+)\)", ln)
                if m:
                    eid = m.group(1)
                    if eid not in seen:
                        seen.add(eid)
                        event_ids.append(eid)
                    last_line = ln
            trips = len(event_ids)
            if last_line:
                uid_m = re.search(r"\buid=(\S+)", last_line)
                comm_m = re.search(r'\bcomm="([^"]+)"', last_line)
                exe_m = re.search(r'\bexe="([^"]+)"', last_line)
                latest = {
                    "event_id": event_ids[-1] if event_ids else "",
                    "uid": uid_m.group(1) if uid_m else "unknown",
                    "comm": comm_m.group(1) if comm_m else "unknown",
                    "exe": exe_m.group(1) if exe_m else "",
                }
    except Exception as exc:
        print(f"[active-defense-monitor] {exc}", file=sys.stderr)

    return {
        "canary_dir": str(CANARY_DIR),
        "vault_present": vault_present,
        "decoy_count": len(decoys),
        "decoys": decoys,
        "auditd_active": audit_active,
        "event_ids": event_ids,
        "trips_total": trips,
        "latest_trip": latest,
    }


def _read_crowdsec() -> dict[str, Any]:
    active = False
    decisions: list[dict[str, Any]] = []
    try:
        r = subprocess.run(["systemctl", "is-active", "crowdsec.service"], capture_output=True, text=True, timeout=3, check=False)
        active = r.stdout.strip() == "active"
    except Exception as exc:
        print(f"[active-defense-monitor] {exc}", file=sys.stderr)
    if active:
        try:
            r = subprocess.run(["cscli", "decisions", "list", "-o", "json"], capture_output=True, text=True, timeout=5, check=False)
            if r.returncode == 0 and r.stdout.strip():
                parsed = json.loads(r.stdout)
                if isinstance(parsed, list):
                    decisions = parsed
        except Exception as exc:
            print(f"[active-defense-monitor] {exc}", file=sys.stderr)
    return {
        "crowdsec_active": active,
        "active_bans": len(decisions),
        "decisions": decisions[:10],
    }


def _push_alert(title: str, detail: str, severity: str, dedup_key: str, payload: dict[str, Any]) -> str | None:
    try:
        lib_dir = os.environ.get("AQ_LIB_DIR", "").strip()
        if not lib_dir:
            lib_dir = str(Path(__file__).resolve().parents[1] / "ai" / "lib")
        if lib_dir not in sys.path:
            sys.path.insert(0, lib_dir)
        import attention_queue as aq  # type: ignore
        return aq.push(
            source="ai-active-defense-monitor",
            severity=severity,
            autonomy_boundary="human_gate",
            title=title[:80],
            detail=detail,
            proposed_action="Review intrusion telemetry on the Dashboard Security panel and inspect auditd/tarpit logs.",
            payload=payload,
            dedup_key=dedup_key,
            why="Automated active-defense sensor detected honeypot, canary, or CrowdSec activity",
            next_step="Open http://127.0.0.1:8889 (Security -> Active Defense) or run: sudo ausearch -k aq_canary_trip -ts recent",
            command="python3 scripts/ai/aq-threat-attrib status --json",
        )
    except Exception as exc:
        print(f"[active-defense-monitor] alert push error: {exc}", file=sys.stderr)
        return None


def run_once(write_files: bool = True) -> dict[str, Any]:
    prev: dict[str, Any] = {}
    if STATE_FILE.exists():
        try:
            prev = json.loads(STATE_FILE.read_text(encoding="utf-8"))
        except Exception:
            prev = {}

    tarpit = _scrape_tarpit()
    canary = _read_canary_trips()
    crowdsec = _read_crowdsec()
    now = _now_iso()

    events: list[dict[str, Any]] = list(prev.get("recent_events") or [])
    alerts_emitted: list[str] = []

    previous = prev.get("external_connections")
    prev_ips = prev.get("external_ips") if isinstance(prev.get("external_ips"), dict) else {}
    if previous is not None and tarpit["external_connections"] > previous:
        delta = tarpit["external_connections"] - previous
        counts = tarpit["external_ips"]
        seconds = tarpit["external_trapped_seconds"]
        ip_deltas = {
            ip: cnt - int(prev_ips.get(ip, 0))
            for ip, cnt in counts.items()
            if cnt > int(prev_ips.get(ip, 0))
        }
        active_deltas = ip_deltas or counts
        sources = sorted(active_deltas, key=lambda ip: (active_deltas[ip], counts.get(ip, 0)), reverse=True)
        top = sources[0]
        details = ", ".join(
            f"{ip} (+{active_deltas[ip]}, total {counts[ip]}, {seconds.get(ip, 0):g}s)"
            for ip in sources
        )
        ev = {
            "ts": now,
            "kind": "ssh_tarpit_trap",
            "severity": "high",
            "summary": f"SSH Tarpit +{delta} external connections. Sources: {details}",
            "defense_action": "Stalled attacker in infinite slow-drip SSH banner loop (endlessh-go :2222)",
        }
        events.insert(0, ev)
        # Stable dedup_key coalesces repeat external tarpit alerts into one updated alert.
        aid = _push_alert(
            title=f"SSH Tarpit +{delta} {top} (+{active_deltas[top]})",
            detail=f"{ev['summary']}. Defensive action: {ev['defense_action']}.",
            severity="high",
            dedup_key="active-defense-tarpit-activity",
            payload={"tarpit": tarpit},
        )
        if aid:
            alerts_emitted.append(aid)

    previous_ids = prev.get("canary_seen_ids", [])
    seen_ids = set(previous_ids)
    event_ids = canary.pop("event_ids", [])
    new_ids = [eid for eid in event_ids if eid not in seen_ids]
    delta = len(new_ids)
    canary_total = int(prev.get("canary_trips", 0)) + delta
    if delta:
        lt = canary.get("latest_trip") or {}
        ev = {
            "ts": now,
            "kind": "canary_vault_trip",
            "severity": "critical",
            "summary": f"Canary Vault tripped +{delta} time(s) (total={canary_total}, uid={lt.get('uid', '?')}, comm={lt.get('comm', '?')})",
            "defense_action": "Blocked access via kernel DAC (0750 root:root) and logged immutable kernel auditd event (-k aq_canary_trip)",
        }
        events.insert(0, ev)
        aid = _push_alert(
            title=f"CANARY TRIP: Honey-token accessed (+{delta}, total {canary_total})",
            detail=f"{ev['summary']}. Defensive action: {ev['defense_action']}.",
            severity="high",
            dedup_key="active-defense-canary-trip",
            payload={"canary": canary},
        )
        if aid:
            alerts_emitted.append(aid)

    if "crowdsec_bans" in prev and crowdsec["active_bans"] > int(prev["crowdsec_bans"]):
        delta = crowdsec["active_bans"] - int(prev["crowdsec_bans"])
        ev = {
            "ts": now,
            "kind": "crowdsec_ban",
            "severity": "high",
            "summary": f"CrowdSec issued +{delta} new IP ban(s) (active={crowdsec['active_bans']})",
            "defense_action": "Enforced automated IP block via CrowdSec nftables bouncer",
        }
        events.insert(0, ev)
        aid = _push_alert(
            title=f"CrowdSec blocked +{delta} hostile IP(s) (active {crowdsec['active_bans']})",
            detail=f"{ev['summary']}. Defensive action: {ev['defense_action']}.",
            severity="high",
            dedup_key="active-defense-crowdsec-ban",
            payload={"crowdsec": crowdsec},
        )
        if aid:
            alerts_emitted.append(aid)

    events = events[:25]

    canary["window_trips"] = canary["trips_total"]
    canary["trips_total"] = canary_total

    snapshot = {
        "schema_version": "aq.active_defense.v2",
        "timestamp": now,
        "ssh_tarpit": tarpit,
        "canary_vault": canary,
        "crowdsec": crowdsec,
        "recent_events": events,
        "alerts_emitted_last_run": alerts_emitted,
    }

    # Emit live active-defense telemetry onto the local ai-nats event spine
    try:
        lib_dir = os.environ.get("AQ_LIB_DIR", "").strip()
        if not lib_dir:
            lib_dir = str(Path(__file__).resolve().parents[1] / "ai" / "lib")
        if lib_dir not in sys.path:
            sys.path.insert(0, lib_dir)
        import nats_events  # type: ignore
        nats_events.publish(
            "ouros.defense.sweep",
            {
                "tarpit_connections": tarpit["total_connections"],
                "canary_trips": canary_total,
                "crowdsec_bans": crowdsec["active_bans"],
                "alerts_emitted": len(alerts_emitted),
            },
        )
    except Exception as exc:
        print(f"[active-defense-monitor] {exc}", file=sys.stderr)

    if write_files:
        STATE_DIR.mkdir(parents=True, exist_ok=True)
        new_state = {
            "updated_at": now,
            "external_connections": tarpit["external_connections"] if tarpit["reachable"] else previous,
            "external_ips": tarpit["external_ips"] if tarpit["reachable"] else prev_ips,
            "tarpit_connections": tarpit["total_connections"],
            "canary_trips": canary_total,
            "canary_seen_ids": list(event_ids) if event_ids else previous_ids,
            "crowdsec_bans": crowdsec["active_bans"],
            "recent_events": events,
        }
        STATE_FILE.write_text(json.dumps(new_state, indent=2) + "\n", encoding="utf-8")
        STATUS_FILE.write_text(json.dumps(snapshot, indent=2) + "\n", encoding="utf-8")
        with suppress(OSError):
            os.chmod(STATUS_FILE, 0o644)

    return snapshot


def main() -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "Active defense").splitlines()[0])
    ap.add_argument("--dry-run", action="store_true", help="Read sensors without writing state/status files")
    args = ap.parse_args()
    snap = run_once(write_files=not args.dry_run)
    print(json.dumps(snap, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
