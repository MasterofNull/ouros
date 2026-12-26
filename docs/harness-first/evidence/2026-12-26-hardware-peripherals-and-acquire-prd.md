# Evidence — Workstation Hardware Peripherals Baseline & Ouros Acquire PRD

- **Date:** 2026-12-26
- **Branch:** `feat/hardware-peripherals-and-acquire-prd`
- **Owner / Lane:** Gemini (`Simurg@gemini`)

## Objective
1. Add a declarative, desktop-gated workstation peripheral baseline (`nix/modules/hardware/peripherals.nix`) enabling Thunderbolt/USB4 (`bolt`), external monitor DDC/CI (`i2c`) & ICC color (`colord`), FIDO2/YubiKey smartcards (`pcscd` + udev), driverless AirPrint/AirScan (`sane` + `avahi`), Logitech wireless (`hardware.logitech.wireless`), virtual input (`uinput`), QMK/Vial WebHID (`MODE="0600", TAG+="uaccess"`), Android ADB/Fastboot udev rules, auto-mount (`udisks2`/`gvfs`), and PipeWire high-res Bluetooth audio codecs (`sbc-xq`/`msbc`/`hw-volume`).
2. Author `.agent/PROJECT-OUROS-ACQUIRE-PRD.md` specifying the Prism Launcher–style browser-assisted `ouros acquire` workflow (zero stored remote API tokens, hardware-fit catalog, `~/Downloads` watcher + SHA-256/GGUF verification + atomic placement, `ouros://acquire` URI handler).

## Validation
- `nix fmt -- --ci nix/modules/hardware/peripherals.nix nix/modules/hardware/default.nix` & `statix check`: PASS (0 warnings)
- `python3 scripts/testing/test-peripherals-nix-module.py`: PASS
- `ruff check scripts/testing/test-peripherals-nix-module.py` & `basedpyright`: PASS
- `nix eval .#nixosConfigurations.hyperd-ai-dev.config.system.build.toplevel.drvPath`: PASS (removed NixOS 26.11 deprecated `android-udev-rules` and `enableGraphical`)
- `scripts/governance/tier0-validation-gate.sh --pre-commit`: PASS
