# nix/modules/hardware/peripherals.nix
#
# Declarative workstation peripheral & developer-hardware baseline.
# Active on desktop hosts (mySystem.roles.desktop.enable && !mySystem.roles.server.enable);
# every option uses lib.mkDefault so individual hosts can override cleanly.
{
  config,
  lib,
  pkgs,
  ...
}: let
  cfg = config.mySystem;
  isDesktop = (cfg.roles.desktop.enable or false) && !(cfg.roles.server.enable or false);
  optPkg = name: lib.optional (pkgs ? ${name}) pkgs.${name};
in {
  config = lib.mkIf isDesktop {
    boot.kernelParams = lib.mkAfter ["usbcore.autosuspend=-1"];
    hardware = {
      # External monitor DDC/CI brightness/input control
      i2c.enable = lib.mkDefault true;

      # Driverless LAN scanner auto-discovery (AirScan)
      sane = {
        enable = lib.mkDefault true;
        extraBackends = lib.mkAfter (optPkg "sane-airscan");
      };

      # Logitech Unifying / Bolt wireless peripherals + Wayland virtual input
      logitech.wireless.enable = lib.mkDefault true;
      uinput.enable = lib.mkDefault true;

      # QMK firmware flashing udev rules
      keyboard.qmk.enable = lib.mkDefault true;
    };

    services = {
      # Thunderbolt 3/4 / USB4 dock & eGPU authorization
      hardware.bolt.enable = lib.mkDefault true;

      # ICC color profile management
      colord.enable = lib.mkDefault true;

      # Hardware security keys & smartcards (FIDO2 / YubiKey / Nitrokey / GPG)
      pcscd.enable = lib.mkDefault true;

      # Driverless LAN printer & scanner mDNS discovery (AirPrint / AirScan)
      avahi = {
        enable = lib.mkDefault true;
        nssmdns4 = lib.mkDefault true;
        openFirewall = lib.mkDefault true;
      };

      # FIDO2 / smartcard + Vial WebHID udev rules.
      # Vial uaccess rule is installed at priority 70 (strictly before 73-seat-late.rules).
      # (Android ADB/Fastboot uaccess rules are built into systemd on NixOS 26.11.)
      udev = {
        extraRules = ''
          SUBSYSTEM=="usb", ATTR{bDeviceClass}=="09", ATTR{power/control}="on"
        '';
        packages = lib.mkAfter (
          optPkg "yubikey-personalization"
          ++ optPkg "libu2f-host"
          ++ [
            (pkgs.writeTextDir "etc/udev/rules.d/70-vial-webhid.rules" ''
              KERNEL=="hidraw*", SUBSYSTEM=="hidraw", ATTRS{serial}=="*vial:f64c2b3c*", MODE="0600", TAG+="uaccess"
            '')
          ]
        );
      };

      # Plug-and-play external drives, SD cards, phones (MTP), and cameras (PTP)
      udisks2.enable = lib.mkDefault true;
      gvfs.enable = lib.mkDefault true;

      # High-res Bluetooth audio codecs + automatic headset mic switching
      pipewire.wireplumber.extraConfig."11-bluetooth-codecs" = {
        "monitor.bluez.properties" = {
          "bluez5.enable-sbc-xq" = true;
          "bluez5.enable-msbc" = true;
          "bluez5.enable-hw-volume" = true;
        };
      };
    };
  };
}
