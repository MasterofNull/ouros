#!/usr/bin/env python3
"""Check passive BlueZ polling, cache expiry and BLE HID defaults."""

import json
import runpy
import subprocess
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]


class BluetoothTest(unittest.TestCase):
    def test_poll(self):
        read = runpy.run_path(str(ROOT / "scripts/system/ouros-quickshell-telemetry"))["_read_bluetooth"]
        objects = {"/adapter": {"org.bluez.Adapter1": {"Powered": {"data": True}}}}
        for index in range(3):
            properties = dict(Address=str(index), Name="Mouse", Paired=index < 2,
                              Connected=index != 1, Icon="input-mouse")
            objects[f"/device{index}"] = {
                "org.bluez.Device1": {k: {"data": v} for k, v in properties.items()}
            }
        output = json.dumps({"type": "a{oa{sa{sv}}}", "data": [objects]})
        with patch.dict("os.environ", OUROS_BT_POLL_TTL_S="15"), \
             patch("time.monotonic", side_effect=[0, 14.99, 15]), \
             patch.dict(read.__globals__, _run=unittest.mock.Mock(return_value=(0, output))):
            run = read.__globals__["_run"]
            state = read()
            self.assertTrue(state["powered"])
            self.assertEqual(len(state["paired"]), 2)
            self.assertEqual(state["connected_count"], 1)
            self.assertEqual(state["paired"][0]["icon"], "input-mouse")
            self.assertEqual(read(), state)
            run.assert_called_once_with([
                "busctl", "--json=short", "call", "org.bluez", "/",
                "org.freedesktop.DBus.ObjectManager", "GetManagedObjects",
            ], timeout=0.5)
            read()
            self.assertEqual(run.call_count, 2)

    def test_nix(self):
        path = ROOT / "nix/modules/hardware/bluetooth-hid-stability.nix"
        subprocess.run(["nix-instantiate", "--parse", path], stdout=subprocess.DEVNULL, check=True)
        self.assertIn("MaxConnectionInterval = lib.mkDefault 15;", path.read_text())
        self.assertIn("ConnectionSupervisionTimeout = lib.mkDefault 600;", path.read_text())


if __name__ == "__main__":
    unittest.main()
