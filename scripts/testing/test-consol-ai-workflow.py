import subprocess
from pathlib import Path

root = Path(__file__).resolve().parents[2]
install = (root / "nix/modules/core/ouros-cli.nix").read_text().splitlines()
for suffix in ("context-packet", "temporal-run", "trajectory-collect", "replay-run"):
    canonical = f"ouros-{suffix}"
    alias = f"aq-{suffix}"
    assert f'      install -m 0755 ${{../../../scripts/ai/{canonical}}} "$out/bin/{canonical}"' in install
    assert f'      ln -s {canonical} "$out/bin/{alias}"' in install
    outputs = []
    for name in (canonical, alias):
        outputs.append(subprocess.check_output([root / "scripts/ai" / name, "--help"], timeout=15))
    assert outputs[0] == outputs[1], suffix
    print(f"PASS {suffix}")
