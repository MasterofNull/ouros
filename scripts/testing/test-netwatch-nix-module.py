#!/usr/bin/env python3
"""Offline checks for the declarative Netwatch policy."""
import textwrap
from pathlib import Path

security = Path(__file__).resolve().parents[2] / "nix/modules/security"
module = (security / "netwatch.nix").read_text()
assert "./netwatch.nix" in (security / "default.nix").read_text()
for option in ("enable", "enableOpenSnitch", "hideProcPid"):
    assert f"{option} = lib.mkEnableOption" in module
assert "config = lib.mkIf cfg.enable {" in module
assert "tetragon.enable = lib.mkDefault true;" in module
assert 'ProcMonitorMethod = "ebpf";' in module
assert 'DefaultAction = "allow";' in module
assert '"hidepid=2"' in module
assert "sigkill" not in module.lower()
policy = textwrap.dedent(module.split(".yaml\".text = ''", 1)[1].split("'';", 1)[0]).strip()
assert policy == """apiVersion: cilium.io/v1alpha1
kind: TracingPolicy
metadata:
  name: ouros-netwatch-egress
spec:
  kprobes:
    - call: tcp_v4_connect
      syscall: false
      args:
        - {index: 0, type: sock}
    - call: udp_sendmsg
      syscall: false
      args:
        - {index: 0, type: sock}
    - call: security_file_open
      syscall: false
      args:
        - {index: 0, type: file}
      selectors:
        - matchArgs:
            - index: 0
              operator: Prefix
              values: ["/proc/"]
          matchActions:
            - action: Post"""
print("Netwatch checks passed")
