#!/usr/bin/env python3
"""Exercise the offline scorecard and its independent grade floors."""

import ast
import asyncio
import json
import runpy
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
CLI = ROOT / "scripts/system/ouros-grade"


class GradeTest(unittest.TestCase):
    def test_timeout_kills_background_child(self) -> None:
        run = runpy.run_path(str(CLI))["run"]
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with self.assertRaises(subprocess.TimeoutExpired):
                run(root, "bash", "-c", "sleep 10 & echo $! > child.pid; wait", timeout=1)
            status = Path("/proc") / (root / "child.pid").read_text().strip() / "stat"
            for _ in range(100):
                if not status.exists() or status.read_text().split()[2] == "Z":
                    return
                import time
                time.sleep(0.01)
            self.fail("background child survived gate timeout")

    def test_live_flush_receipt(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "receipt.json"
            path.write_text(json.dumps({"ok": True, "active_generation": "/generation"}))
            with patch.dict("os.environ", OUROS_FLUSH_RECEIPT=str(path)):
                receipt = runpy.run_path(str(CLI))["live_flush_receipt"]()
            self.assertIs(receipt["present"], True)
            self.assertIs(receipt["ok"], True)

    def test_broker_payload(self) -> None:
        script = CLI.with_name("ouros-review-escape")
        with tempfile.TemporaryDirectory() as directory:
            argv = [str(script), "record", "--ledger", str(Path(directory) / "log"),
                    "--pr", "7", "--round", "1", "--verdict", "FAIL",
                    "--findings-text", "installed route", "--json"]
            with patch.object(sys, "argv", argv), patch("urllib.request.urlopen") as send, patch("builtins.print") as output:
                send.return_value.__enter__.return_value.status = 201
                runpy.run_path(str(script), run_name="__main__")
                request = send.call_args.args[0]
                row = json.loads(output.call_args.args[0])
                self.assertTrue(row["broker_stored"])
                self.assertEqual(json.loads(request.data), {"facts": [{
                    "fact": json.dumps({key: row[key] for key in (
                        "anti_pattern", "golden_pattern", "recommended_guard")}),
                    "fact_key": "review-escape:7:1",
                    "memory_type": "procedural",
                }]})

    def test_review_escape(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            cmd = [sys.executable, str(CLI.with_name("ouros-review-escape"))]
            flags = ["--ledger", str(Path(directory) / "nested/log"), "--json"]
            for number, verdict in enumerate(["FAIL", "PASS"], 1):
                row = json.loads(subprocess.check_output([*cmd, "record", *flags, "--no-broker",
                    "--pr", "7", "--round", str(number), "--verdict", verdict, "--findings-text", "installed route"]))
                self.assertEqual(row["escape_classes"], ["packaging_path_escape", "live_route_escape"])
            metrics = json.loads(subprocess.check_output([*cmd, "summary", *flags]))
            self.assertEqual(metrics["total_records"], 2)
            self.assertEqual(metrics["avg_rounds_to_pass"], 2.0)
            self.assertEqual(metrics["by_class"]["live_route_escape"], 2)

    def test_flush_plan(self) -> None:
        plan = json.loads(subprocess.check_output([sys.executable, str(CLI.with_name("ouros-live-flush")), "--dry-run", "--json"]))
        self.assertEqual(len(plan["checks"]), 13)
        self.assertEqual(set(plan["checks"].values()), {"planned"})

    def test_alerts(self):
        with tempfile.TemporaryDirectory() as directory:
            queue = Path(directory) / "ATTENTION.json"
            env = {"ATTENTION_QUEUE_DIR": directory, "AQ_NO_DESKTOP_NOTIFY": "1",
                       "ATTENTION_MIRROR_PATH": str(Path(directory) / "mirror")}
            with patch.dict("os.environ", env), patch.dict(sys.modules):
                main = runpy.run_path(str(CLI))["main"]
                rows = {name: {"grade": "A+", "score": 100} for name in main.__globals__["SYSTEMS"]}
                rows["security"] = {"grade": "B", "score": 80}
                lock = json.loads((ROOT / "config/ouros-grade-floor.json").read_text())
                lock["floors"]["security"] = "A+"
                lock["last_calibrated"] = "2000-01-01"
                floor = Path(directory) / "floor.json"
                floor.write_text(json.dumps(lock))
                argv = [str(CLI), "--json", "--repo-root", str(ROOT), "--check-floor", str(floor)]
                with patch.dict(main.__globals__, measure=lambda root: rows,
                                frontier_probes=lambda root: {"probe": "pass"}):
                    for flags, count in [([], None), (["--emit-alerts"], 2),
                                         (["--emit-alerts", "--propose-graduation"], 1),
                                         (["--emit-alerts", "--propose-graduation"], 0)]:
                        with patch.object(sys, "argv", argv + flags), patch("builtins.print") as show:
                            self.assertEqual(main(), 1)
                        output = json.loads(show.call_args_list[0].args[0])
                        self.assertIn("review_escape_metrics", output)
                        if count is None:
                            self.assertFalse(queue.exists())
                            self.assertNotIn("alerts_emitted", output)
                        else:
                            self.assertEqual(len(output["alerts_emitted"]), count)
                alerts = json.loads(queue.read_text())["alerts"]
                self.assertEqual(len(alerts), 3)
                for boundary, severity in [("REVIEW", "medium"), ("GATE", "high"),
                                           ("ACCEPTANCE", "medium")]:
                    alert = next(row for row in alerts if f"[{boundary}]" in row["title"])
                    self.assertEqual(alert["severity"], severity)
                    self.assertEqual(alert["source"], "ouros-grade")

    def test_dashboard(self) -> None:
        import httpx
        from fastapi import FastAPI

        with patch.object(sys, "path", [str(ROOT / "dashboard/backend"), *sys.path]), \
                patch.dict("os.environ", {"REPO_ROOT": str(ROOT), "OUROS_REPO_ROOT": ""}):
            from api.routes import aistack, grade

            security_dir = ROOT / "scripts/security"
            sys.path[:] = [entry for entry in sys.path if Path(entry).resolve() != security_dir]
            summary = aistack._advisory_catalog_summary()
            if not summary["available"]:
                self.assertEqual(summary["error"], "FileNotFoundError")
                self.assertFalse((ROOT / ".agent/state/advisory-promotions.json").exists())
            self.assertNotIn(str(security_dir), sys.path)

            rows = {name: {"grade": "F", "score": 0} for name in
                    ("security", "verification", "zero_debt", "performance", "ux")}
            rows["security"]["gates"] = {"a": "pass", "b": "fail", "c": "timeout"}
            rows["zero_debt"].update(broken_exempt=2, expired_exempt=1)
            app = FastAPI()
            app.include_router(grade.router, prefix="/api")
            with patch.object(grade, "_check_auth"), patch.object(
                grade.subprocess, "run", return_value=subprocess.CompletedProcess([], 1, json.dumps(dict(rows, rubric={"version": "test"})))
            ) as run:
                async def fetch():
                    async with httpx.AsyncClient(
                        transport=httpx.ASGITransport(app=app), base_url='http://testserver'
                    ) as client:
                        return await client.get("/api/grade")

                response = asyncio.run(fetch())
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json()["rubric"], {"version": "test"})
            self.assertEqual(response.json()["subsystems"], rows)
            self.assertEqual(response.json()["repo_root"], str(ROOT))
            self.assertEqual(run.call_args.args[0][-1], str(ROOT))

    def test_measure_uses_behavior(self) -> None:
        tree = ast.parse(CLI.read_text())
        measure = next(node for node in tree.body
                       if isinstance(node, ast.FunctionDef) and node.name == "measure")
        self.assertFalse(any(isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                             and node.func.attr == "is_file" for node in ast.walk(measure)))

    def test_gate_timeout(self) -> None:
        measure = runpy.run_path(str(CLI))["measure"]

        def simulate(root, *args, timeout=20.0):
            if str(args[-1]).endswith("check-gitleaks-ci-parity.sh"):
                self.assertEqual(timeout, 20.0)
                raise subprocess.TimeoutExpired(args, timeout)
            return subprocess.CompletedProcess(args, 1, "")

        with patch.dict(measure.__globals__, run=simulate):
            security = measure(ROOT)["security"]
        self.assertEqual(security["gates"]["check-gitleaks-ci-parity.sh"], "timeout")
        self.assertEqual(list(security["gates"].values()).count("fail"), 4)
        self.assertEqual(security["score"], 0)

    def test_probe_interpreters(self) -> None:
        grade = runpy.run_path(str(CLI))
        with patch.dict("os.environ", {"BASH_BIN": "/bin/bash", "PATH": "/usr/bin:/bin"}), \
                patch.dict(grade["measure"].__globals__, run=unittest.mock.Mock(
                    return_value=subprocess.CompletedProcess([], 1, ""))) as namespace:
            grade["measure"](ROOT)
            grade["frontier_probes"](ROOT)
            commands = [call.args[1:] for call in namespace["run"].call_args_list]
        for name, interpreter in (("ouros", "/bin/bash"), ("ouros-utcp-export", sys.executable),
                                  ("ouros-vm", sys.executable)):
            launches = [args[0] for args in commands if Path(args[1]).name == name]
            if name == "ouros-utcp-export" and not CLI.with_name(name).is_file():
                self.assertEqual(launches, [])
            else:
                self.assertEqual(launches, [interpreter, interpreter])

    def test_store_path_with_configured_root(self) -> None:
        main = runpy.run_path(str(CLI))["main"]
        main.__globals__["__file__"] = "/nix/store/fake-ouros-grade"
        with patch.dict("os.environ", {"OUROS_REPO_ROOT": str(ROOT)}), \
                patch.object(sys, "argv", ["ouros-grade"]), patch("builtins.print"):
            self.assertEqual(main(), 0)

    def test_systemd_environment(self) -> None:
        for configured in ("", str(ROOT)):
            with self.subTest(root=configured):
                result = subprocess.run(
                    [sys.executable, CLI, "--json"], cwd="/tmp", capture_output=True, check=False,  # noqa: S108
                    env={"HOME": str(Path.home()), "PATH": "/usr/bin:/bin",
                         "OUROS_REPO_ROOT": configured},
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                rubric = json.loads(result.stdout)["rubric"]
                self.assertEqual(rubric["version"], "2026-Q4")
                self.assertIsInstance(rubric["calibration_stale"], bool)
                self.assertEqual(rubric["frontier_probes"], {
                    "utcp_v11_manual": "pass" if CLI.with_name("ouros-utcp-export").is_file() else "unavailable", "vm_host_tests_declared": "pass",
                })

    def test_floor(self) -> None:
        result = subprocess.run([CLI, "--json"], cwd=ROOT, check=True, capture_output=True)
        rows = json.loads(result.stdout)
        rows.pop("rubric")
        self.assertEqual(set(rows.pop("live_flush_receipt")), {
            "present", "ok", "generation_matches", "timestamp", "active_generation",
        })
        self.assertEqual(set(rows.pop("review_escape_metrics")), {"total_records", "escape_count", "avg_rounds_to_pass", "by_class"})
        self.assertEqual(set(rows), {"security", "verification", "zero_debt", "performance", "ux"})
        grades = ["F", "D", "C", "B", "A", "A+"]
        for row in rows.values():
            self.assertIn(row["grade"], grades)
            self.assertTrue(0 <= row["score"] <= 100)
        verification = rows["verification"]
        debt = rows["zero_debt"]
        broken = verification["broken_exempt"]
        self.assertEqual(debt["broken_exempt"], broken)
        self.assertEqual(debt["score"], max(0, 100 - 2 * (broken + debt["expired_exempt"])))
        declared = round(60 * verification["covered"] / max(1, verification["suites"]))
        mutated = round(40 * verification["mutated_gates"] / max(1, verification["total_gates"]))
        self.assertEqual(verification["score"], max(0, declared + mutated - broken))
        self.assertGreaterEqual(rows["performance"]["list_ms"], 0)
        main = runpy.run_path(str(CLI))["main"]
        rows["security"]["grade"] = "C"
        with patch.dict(main.__globals__, measure=lambda root: rows), \
                patch.object(sys, "argv", [str(CLI), "--repo-root", str(ROOT)]), \
                patch("builtins.print") as show:
            self.assertEqual(main(), 1)
        show.assert_called_with("Below floor:", "security", file=sys.stderr)

    def test_command(self) -> None:
        commands = subprocess.check_output([ROOT / "scripts/system/ouros", "--list"], text=True)
        self.assertIn("grade", commands.splitlines())


if __name__ == "__main__":
    unittest.main()
