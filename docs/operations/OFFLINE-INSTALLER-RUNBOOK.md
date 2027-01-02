# Offline installer

**Status:** Active
**Owner:** Ouros Maintainers
**Last Updated:** 2026-12-30


## ISO and USB preparation

Verify the target architecture's NixOS installer ISO against its signed checksum. Confirm the USB device identity and write the image using an image writer. Prepare separate encrypted transfer media.

Import lite on the minimal host. Declare installed RAM in mySystem.hardware.systemRamGb and configure disks, bootloader, isolation and SOPS identity. Obtain owner approval for the machine and licensed GGUF of at most 4 GiB. Pin its digest and set mySystem.aiStack.llamaCpp.model. Back up the prior generation and data.

## Local binary cache

On a connected builder in the locked checkout set HOST to the configuration name and MEDIA to the transfer mount. Build for the target architecture.

```sh
nix build ".#nixosConfigurations.$HOST.config.system.build.toplevel" --out-link result
nix copy --to "file://$MEDIA/cache" ./result
readlink -f result > "$MEDIA/system"
nix flake archive --json --to "file://$MEDIA/cache" . > "$MEDIA/inputs.json"
```

Sign the cache with the trusted builder key. Transfer the exact checkout, lockfile, encrypted secrets, model and signed manifest. Provision the public key independently. Rehearse offline with a clean store.

## Offline installation and flake switch

Boot disconnected. Verify the manifest and configure the trusted public key in Nix. Mount the target root at /mnt and boot partitions per host configuration. Provision the identity and verified model at their target paths with restricted permissions. Mount the media and set MEDIA again.

```sh
system=$(cat "$MEDIA/system")
nix copy --offline --from "file://$MEDIA/cache" "$system"
nixos-install --root /mnt --system "$system" --no-channel-copy
```

Boot the target, restore the checkout and trusted key, mount the media and reset HOST and MEDIA. From the checkout run

```sh
jq -r '.. | objects | .path? // empty' "$MEDIA/inputs.json" |
  xargs -r nix copy --offline --from "file://$MEDIA/cache"
sudo nixos-rebuild switch --offline --flake ".#$HOST"
```

## Post-boot verification

For lite installs, require zero failed units from `systemctl --failed`, an active result from `systemctl is-active llama-cpp.service` and a successful response from `curl -fsS http://127.0.0.1:8080/health` using the default endpoint. When mcpServers and the coordinator are enabled, run `ouros-live-flush --json` from /tmp and check the ouros-boot-verify.service receipt. Exercise authenticated inference and verify missing credentials and unauthorized actions are rejected. Check firewall, AppArmor, persistence across reboot and peak RAM under load. Stop acceptance on failure.

## Rollback

Choose the prior generation at boot or run `sudo nixos-rebuild switch --rollback`. Restore matching credentials and model and repeat verification. For a first installation restore the backup from the installer.
