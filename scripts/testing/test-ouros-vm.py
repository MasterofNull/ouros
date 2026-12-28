#!/usr/bin/env python3
"""Exercise VM planning and cleanup without starting QEMU."""
import io
import json
import os
import runpy
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, call, patch

cli = runpy.run_path(str(Path(__file__).resolve().parents[1] / "system/ouros-vm"))
config = {
    "vm": "/example",
    "hostname": "test",
    "user": "guest",
    "ports": {"commandCenterApi": 8889, "mcpHybrid": 8003, "mcpAidb": 8002},
}


class VMTest(unittest.TestCase):
    def test_host_tests_from_tmp(self):
        root = Path(__file__).resolve().parents[2]
        output = subprocess.check_output(
            [root / "scripts/system/ouros-vm", "verify", "--list-host-tests"],
            cwd=tempfile.gettempdir(),
            env={**os.environ, "OUROS_REPO_ROOT": str(root)},
        )
        self.assertEqual(json.loads(output), cli["host_tests"](root))

    def test_plan(self):
        args = cli["parse"](["dev", "--port-offset", "9000"])
        self.assertEqual(args.target, "ouros-vm-ai-dev")
        spec = cli["plan"](args, Path.cwd(), config)
        self.assertEqual(spec["forwards"], [(17889, 8889), (17003, 8003), (17002, 8002), (11222, 22)])
        self.assertEqual(Path(spec["env"]["NIX_DISK_IMAGE"]).parent, Path(tempfile.gettempdir()))

    def test_dry_run(self):
        with patch("subprocess.check_output", return_value=json.dumps(config)), \
                patch("sys.stdout", new_callable=io.StringIO) as output:
            self.assertEqual(cli["main"](["verify", "--worktree", ".", "--dry-run", "--json"]), 0)
            spec = json.loads(output.getvalue())
            self.assertEqual(spec["env"]["QEMU_OPTS"], "-display none")
            self.assertEqual(spec["forwards"][-1], [12222, 22])

    def test_host_tests(self):
        manifest = json.loads(Path("config/ci-checks.json").read_text())
        expected = sorted(row["script"] for row in manifest["test_exempt"]
                          if row["class"] == "live-service")
        self.assertGreaterEqual(len(expected), 20)
        with patch("subprocess.check_output", return_value=json.dumps(config)) as evaluate, \
                patch("sys.stdout", new_callable=io.StringIO) as output:
            args = ["verify", "--worktree", "."]
            self.assertEqual(cli["main"]([*args, "--list-host-tests"]), 0)
            evaluate.assert_not_called()
            self.assertEqual(json.loads(output.getvalue()), expected)
            output.seek(0)
            output.truncate()
            self.assertEqual(cli["main"]([*args, "--dry-run", "--include-host-tests"]), 0)
            spec = json.loads(output.getvalue())
            self.assertEqual(spec["host_tests"], expected)
            self.assertEqual([cmd.removeprefix("cd /mnt/worktree && ").split()[1] for cmd in spec["checks"][-len(expected):]], expected)

    def test_verify_health_profile(self):
        with tempfile.TemporaryDirectory() as directory:
            for flags in ([], ["--stub-llm"]):
                with self.subTest(flags=flags):
                    args = cli["parse"](["verify", *flags])
                    spec = cli["plan"](args, Path(directory), config)
                    self.assertEqual(
                        spec["checks"][1],
                        "cd /mnt/worktree && scripts/health/system-health-check.sh --profile vm-clean",
                    )

    def test_verify_identity(self):
        with tempfile.TemporaryDirectory() as directory:
            spec = cli["plan"](cli["parse"](["verify"]), Path(directory), config)
            self.assertTrue(all(check.startswith("cd /mnt/worktree && ") for check in spec["checks"]))
            spec["launch"] = ["false"]
            with patch("subprocess.Popen", side_effect=RuntimeError), patch("subprocess.run") as generate:
                def create_key(args, **kwargs):
                    Path(args[-1] + ".pub").write_text("stub")

                generate.side_effect = create_key
                with self.assertRaises(RuntimeError):
                    cli["launch"](spec)
            self.assertEqual(spec["ssh"][1], "-i")
            self.assertFalse(Path(spec["ssh"][2]).parent.exists())
            self.assertFalse((Path(directory) / ".ouros-vm-authorized-key").exists())

    def test_grade(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            args = cli["parse"](["verify"])
            command = "cd /mnt/worktree && ouros grade"
            self.assertNotIn(command, cli["plan"](args, root, config)["checks"])
            grade = root / "scripts/system/ouros-grade"
            grade.parent.mkdir(parents=True)
            grade.touch()
            self.assertIn(command, cli["plan"](args, root, config)["checks"])

    def test_dev_with_grade(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            grade = root / "scripts/system/ouros-grade"
            grade.parent.mkdir(parents=True)
            grade.touch()
            self.assertNotIn("checks", cli["plan"](cli["parse"](["dev"]), root, config))

    def test_health_profile(self):
        health = Path("scripts/health/system-health-check.sh").read_text()
        selection = health.split("if [[ $profile == vm-clean ]];", 1)[0]
        selection = selection.split("SCRIPT_DIR=", 1)[0]
        selection = selection.replace('/var/lib/llama-cpp/models/active.gguf', '/dev/null/missing')
        script = 'systemd-detect-virt() { return 0; }\n' + selection + 'echo "$profile"'
        for args, expected in [([], "host"), (["--profile", "vm-clean"], "vm-clean")]:
            output = subprocess.check_output(["bash", "-c", script, "health", *args], text=True)
            self.assertEqual(output.strip(), expected)

    def test_clean_units(self):
        health = Path("scripts/health/system-health-check.sh").read_text()
        case = health.split('case "$unit" in', 1)[1].split("esac", 1)[0]
        self.assertEqual(case.split(")", 1)[0].strip().split("|"), [
            "ai-stack.target", "ai-aidb.service", "ai-hybrid-coordinator.service",
            "ai-ralph-wiggum.service", "ai-switchboard.service", "llama-cpp.service",
            "llama-cpp-embed.service", "command-center-dashboard-api.service",
        ])
        self.assertNotIn("*)", case)
        self.assertIn("LoadState", case)
        self.assertIn("$load == loaded", case)

    def test_cache(self):
        with tempfile.TemporaryDirectory() as directory, patch.dict(os.environ, XDG_CACHE_HOME=directory):
            for flags in (["dev", "--no-cache"], ["verify"]):
                spec = cli["plan"](cli["parse"](flags), Path.cwd(), config)
                self.assertIsNone(spec["base_disk"])
            spec = cli["plan"](cli["parse"](["dev"]), Path.cwd(), config)
            base = Path(directory) / "ouros/vm-base/dev/example.qcow2"
            self.assertEqual(spec["base_disk"], str(base))
            verify = cli["plan"](cli["parse"](["verify", "--cache"]), Path.cwd(), config)
            self.assertEqual(verify["base_disk"], str(base.parent.parent / "verify/example.qcow2"))
            base.parent.mkdir(parents=True)
            base.touch()
            with patch("shutil.which", return_value="qemu-img"), patch("subprocess.run") as run:
                cli["launch"](spec)
                run.assert_any_call(["qemu-img", "create", "-f", "qcow2", "-b", str(base),
                                     "-F", "qcow2", spec["env"]["NIX_DISK_IMAGE"]], check=True)

    def test_boot_settle(self):
        spec = cli["plan"](cli["parse"](["verify"]), Path.cwd(), config)
        with patch("subprocess.run") as run:
            run.return_value.returncode = 0
            cli["verify"](Mock(poll=lambda: None), spec)
            self.assertEqual(run.call_args_list[1], call(
                spec["ssh"] + ["for _ in $(seq 1 25); do systemctl is-active --quiet postgresql.service && break; "
                '[ "$(systemctl show -p ActiveState --value postgresql.service)" = "failed" ] && break; '
                "sleep 1; done"],
                check=False, timeout=30))

    def test_cleanup(self):
        spec = cli["plan"](cli["parse"](["dev"]), Path(tempfile.gettempdir()) / "test", config)
        disk = Path(spec["env"]["NIX_DISK_IMAGE"])

        def fail(*args, **kwargs):
            disk.touch(exist_ok=False)
            raise RuntimeError("launch failed")

        with patch("subprocess.run", side_effect=fail), self.assertRaises(RuntimeError):
            cli["launch"](spec)
        self.assertFalse(disk.exists())


class WarmTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        env = patch.dict(os.environ, OUROS_VM_STATE_DIR=temp.name)
        env.start()
        self.addCleanup(env.stop)

    def output(self, *args):
        with patch("sys.stdout", io.StringIO()) as out:
            self.assertEqual(cli["main"](args), 0)
            return json.loads(out.getvalue())

    def test_start(self):
        (self.root / "flake.nix").touch()
        with patch("subprocess.check_output", return_value=json.dumps(config)):
            spec = self.output("start", "--worktree", str(self.root), "--dry-run")
        self.assertEqual(cli["parse"](["start"]).port_offset, 11000)
        self.assertEqual(cli["parse"](["verify"]).port_offset, 10000)
        self.assertIn("13222", spec["ssh"])
        self.assertFalse((self.root / "ouros-vm-ai-dev").exists())

    def running_vm(self):
        folder = self.root / "ouros-vm-ai-dev"
        folder.mkdir()
        (folder / "state.json").write_text(json.dumps({"target": "custom", "ssh": ["ssh"], "worktree": str(self.root)}))
        return patch.dict(cli["main"].__globals__, alive=Mock(return_value=True))

    def test_failed_start(self):
        (self.root / "flake.nix").touch()

        def generate(args, **kwargs):
            if args[0] == "ssh-keygen":
                key = Path(args[-1])
                key.touch()
                key.with_suffix(".pub").touch()

        with patch("subprocess.check_output", return_value=json.dumps(config)), \
                patch("subprocess.run", side_effect=generate), \
                patch("subprocess.Popen", side_effect=OSError), self.assertRaises(OSError):
            cli["main"](["start", "--worktree", str(self.root)])
        self.assertFalse((self.root / ".ouros-vm-authorized-key").exists())
        for name in ("identity", "identity.pub", "state.json"):
            self.assertFalse((self.root / "ouros-vm-ai-dev" / name).exists())

    def test_key_lifecycle(self):
        public = self.root / ".ouros-vm-authorized-key"
        folder = self.root / "ouros-vm-ai-dev"
        spec = {"env": {}, "ssh": ["ssh", "user", "host"], "build": ["nix"], "launch": []}

        def generate(args, **kwargs):
            if args[0] == "ssh-keygen":
                key = Path(args[-1])
                key.touch()
                key.with_suffix(".pub").write_text("public")

        for failure in (None, RuntimeError, KeyboardInterrupt):
            vm = Mock(pid=os.getpid())
            with patch.dict(cli["main"].__globals__, prepare=Mock(return_value=(spec, self.root)),
                            verify=Mock(side_effect=failure), alive=Mock(return_value=False)), \
                    patch("subprocess.run", side_effect=generate), patch("subprocess.Popen", return_value=vm):
                if failure:
                    with self.assertRaises(failure):
                        self.output("start")
                    vm.kill.assert_called_once()
                    vm.wait.assert_called_once()
                else:
                    self.output("start")
                    self.assertEqual(public.read_text(), "public")
                    self.output("stop")
                self.assertFalse(public.exists())
                for name in ("identity", "identity.pub", "state.json"):
                    self.assertFalse((folder / name).exists())

    def test_snapshots(self):
        for mode, flag in (("snapshot", "-c"), ("restore", "-a")):
            with patch("subprocess.run") as run:
                cli["main"]([mode, "base"])
                run.assert_called_once_with(["qemu-img", "snapshot", flag, "base",
                                             str(self.root / "ouros-vm-ai-dev/disk.qcow2")], check=True)
        with self.running_vm(), patch("subprocess.run") as run:
            for mode in ("snapshot", "restore"):
                with self.assertRaisesRegex(ValueError, "stop the VM"):
                    cli["main"]([mode, "base"])
            run.assert_not_called()

    def test_switch(self):
        path = "/nix/store/" + "a" * 32 + "-system"
        with self.running_vm(), patch("subprocess.check_output", return_value=path + "\n") as build, \
                patch("subprocess.run") as run:
            with self.assertRaisesRegex(ValueError, "differs"):
                cli["main"](["switch", "--worktree", str(self.root.parent)])
            cli["main"](["switch"])
            self.assertEqual(build.call_args.kwargs["cwd"], self.root)
            self.assertTrue(build.call_args.args[0][-1].endswith(".vmVariant.system.build.toplevel"))
            run.assert_called_once_with(["ssh", f"sudo -n {path}/bin/switch-to-configuration test"
                                         " && ouros-live-flush --json"], timeout=1800, check=False)

    def test_status_switch(self):
        self.assertFalse(self.output("status")["running"])
        with self.running_vm():
            self.assertIn("ouros-live-flush", self.output("switch", "--dry-run")["command"])

    def test_switch_sync_plan(self):
        with self.running_vm():
            plan = self.output("switch", "--sync", "--dry-run", "--worktree", str(self.root))
        self.assertEqual(plan["sync"], [
            str(Path(__file__).resolve().parents[1] / "system/ouros-proto-sync"), "--worktree", str(self.root.resolve()), "--json",
        ])

    def test_names(self):
        for mode in ("snapshot", "restore"):
            for name in ("bad;cmd", "bad\ncmd", "x"*49):
                with self.assertRaises(ValueError):
                    cli["main"]([mode, name, "--dry-run"])

    def test_exec(self):
        folder = self.root / "ouros-vm-ai-dev"
        folder.mkdir()
        (folder / "state.json").write_text(json.dumps({"ssh": ["ssh", "-i", "identity"]}))
        with patch.dict(cli["main"].__globals__, alive=Mock(return_value=True)), patch("subprocess.run") as run:
            cli["main"](["exec", "--", "sudo", "-n", "echo", "a;b"])
            run.assert_called_once_with(["ssh", "-i", "identity", "sudo -n echo 'a;b'"],
                                        timeout=120, check=False)


if __name__ == "__main__":
    unittest.main()
