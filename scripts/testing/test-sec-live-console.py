#!/usr/bin/env python3
"""Exercise local console commands and check dashboard wiring."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import runpy
import tempfile
import time
from unittest.mock import Mock, patch

root = Path(__file__).resolve().parents[2]
cli = root / "scripts/security/ouros-sec"
subprocess.check_call([sys.executable, cli, "--self-test"])
with tempfile.TemporaryDirectory() as directory:
    path = Path(directory) / "status.json"
    now = int(time.time())
    kinds = ("ssh_tarpit_trap", "canary_vault_trip", "crowdsec_ban")
    path.write_text(json.dumps(dict(ssh_tarpit=dict(total_connections=7), canary_vault=dict(trips_total=5),
        crowdsec=dict(active_bans=3), recent_events=[
        dict(ts=now, kind=kind, severity="warning", summary=kind, defense_action="descriptive text") for kind in kinds])))
    queue = Path(directory) / "queue"
    queue.mkdir()
    alerts = queue / "ATTENTION.json"
    alerts.write_text(json.dumps(dict(alerts=[
        dict(created_at=now - 10, title="Review", severity="critical", source="scanner")])))
    env = dict(os.environ, AQ_ACTIVE_DEFENSE_STATUS_FILE=str(path), PATH=directory,
               ATTENTION_QUEUE_DIR=str(queue), ATTENTION_MIRROR_PATH=str(queue / "mirror.json"))

    def run(*args):
        return json.loads(subprocess.check_output([sys.executable, cli, *args, "--json"], env=env))

    assert any(event["action"] == "BLOCKED" for event in run("watch", "--once"))
    rows = run("watch", "--once")
    assert {r["kind"] for r in rows if r["source"] == "defense" and r["time"] == now and r["target"] == r["kind"]} == set(kinds)
    alert = next(r for r in rows if r["target"] == "Review")
    assert alert["severity"] == "critical" and alert["source"] == "scanner" and alert["age_seconds"] >= 10
    top = run("top")["defense"]
    assert (top["ssh_traps"], top["crowdsec_bans"], top["canary_trips"]) == (1, 1, 1)
    os.environ.update({k: env[k] for k in ("ATTENTION_QUEUE_DIR", "AQ_ACTIVE_DEFENSE_STATUS_FILE")})
    collect = runpy.run_path(str(cli))["collect"]
    key = collect.__globals__["watch_key"]
    assert key(alert) == key(dict(alert, age_seconds=alert["age_seconds"] + 5))
    def audit(hours):
        return [dict(__REALTIME_TIMESTAMP=now * 1e6,
                     MESSAGE=f'apparmor="DENIED" profile="sandbox" name="/data" comm="cat" requested_mask="{mask}"')
                for mask in "rwx"], "LIVE"

    data = collect(24, audit)
    assert data["apps"]["cat"]["denied_reads"] == 1
    read = next(r for r in data["events"] if r.get("requested_mask") == "r")
    assert (read["profile"], read["name"], read["comm"]) == ("sandbox", "/data", "cat")
    assert {r["kind"]: r["action"] for r in rows if r["source"] == "defense"} == {
        "crowdsec_ban": "BLOCKED", "canary_vault_trip": "ALERT", "ssh_tarpit_trap": "TARPIT",
    }
    assert data["freshness"] == "LIVE"
    assert data["source_freshness"] == {"defense": "LIVE", "attention": "LIVE", "journal": "LIVE"}
    failed = collect(24, lambda hours: ([], "ERROR"))
    assert failed["source_freshness"]["journal"] == "ERROR"
    assert failed["freshness"] == "STALE"

    mirror = queue / "mirror.json"
    with patch.dict(os.environ, ATTENTION_QUEUE_DIR=str(queue / "absent"),
                    ATTENTION_MIRROR_PATH=str(mirror)):
        reader = Mock(wraps=collect.__globals__["snapshot"])
        with patch.dict(collect.__globals__, snapshot=reader):
            collect(24, audit)
        assert [Path(call.args[0]) for call in reader.call_args_list] == [
            path, mirror]
    with patch("subprocess.run", return_value=subprocess.CompletedProcess([], 1, "", "")):
        assert collect.__globals__["journal"](24) == ([], "LIVE")
    lines = [json.dumps(dict(__REALTIME_TIMESTAMP=now * 1000000 - i - 1,
                             MESSAGE='apparmor="DENIED" name="%d"' % i)) for i in range(201)]
    with patch("subprocess.run", return_value=subprocess.CompletedProcess([], 0, "\n".join(lines), "")):
        capped = collect(24)
    assert capped["truncated"] is True and capped["journal_limit"] == 200
    assert {e["target"] for e in capped["events"] if e["kind"] == "apparmor_denied"} == set(map(str, range(200)))
    status = json.loads(path.read_text())
    status["recent_events"] = []
    path.write_text(json.dumps(status))
    empty = collect(24, audit)
    assert empty["lifetime_totals"] == dict(ssh_traps=7, crowdsec_bans=3, canary_trips=5)
    assert all(empty["apps"].get("defense", {}).get(k, 0) == 0 for k in empty["lifetime_totals"])
    os.utime(alerts, (now - 300, now - 300))
    os.utime(path, (now - 121, now - 121))
    for expected in ("STALE", "MISSING"):
        result = collect(24, audit)
        assert result["freshness"] == "STALE"
        assert result["source_freshness"] == {"defense": expected, "attention": "LIVE", "journal": "LIVE"}
        if expected == "STALE":
            path.rename(path.with_suffix(".saved"))
    path.with_suffix(".saved").rename(path)
    path.touch()
    alerts.rename(queue / "original.json")
    (queue / "mirror.json").write_text(json.dumps(dict(pending_items=["Check", dict(title="Inspect")])))
    assert {"Check", "Inspect"} <= {r["target"] for r in run("watch", "--once")}
    print("producer counts, alert age, mirror strings and AppArmor masks passed")
    report = run("report")
    payload = json.dumps(report["payload"], sort_keys=True, separators=(",", ":"))
    assert type(report["payload"]["timestamp"]) is int
    assert all(row["time"] is None or type(row["time"]) is int for row in report["payload"]["events"])
    assert subprocess.check_output(["node", "-e",
        "process.stdout.write(JSON.stringify(JSON.parse(require('fs').readFileSync(0))))"],
        input=payload.encode()) == payload.encode()
    assert hashlib.sha256(payload.encode()).hexdigest() == report["sha256"]
print("watch, top and report digest passed")
backend = (root / "dashboard/backend/api/routes/aistack.py").read_text()
frontend = (root / "assets/dashboard.js").read_text()
for route in ("/security/privacy-scorecard", "/security/forensic-report"):
    assert f'@router.get("{route}")' in backend and route in frontend
assert all(hook in frontend for hook in ("Security &amp; Privacy Console", ":hover", "Export Forensic Report"))
print("dashboard hooks passed")
