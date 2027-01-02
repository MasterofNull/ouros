{
  config,
  lib,
  pkgs,
  ...
}: let
  cfg = config.mySystem.security;
in {
  options.mySystem.security = {
    ntsTimeSync.enable = lib.mkOption {
      type = lib.types.bool;
      default = true;
      description = "Synchronize time using authenticated NTS sources.";
    };
    pamFaillock.enable = lib.mkOption {
      type = lib.types.bool;
      default = true;
      description = "Configure lockout thresholds for pam_faillock.";
    };
    usbguard.enable = lib.mkOption {
      type = lib.types.bool;
      default = false;
      description = "Enforce USB device policy after enrolling trusted peripherals.";
    };
  };

  config = lib.mkMerge [
    (lib.mkIf cfg.ntsTimeSync.enable {
      services.timesyncd.enable = lib.mkForce false;
      services.chrony = {
        enable = true;
        servers = lib.mkForce [];
        enableNTS = true;
        extraConfig = ''
          nocerttimecheck 1
          server time.cloudflare.com iburst nts
          server nts.netnod.se iburst nts
          server ptbtime1.ptb.de iburst nts
          server ntppool1.time.nl iburst nts
          minsources 2
          authselectmode require
        '';
      };
    })
    (lib.mkIf cfg.pamFaillock.enable {
      # Scope is login and sshd only. greetd, sudo and su are excluded.
      security.pam.services = lib.genAttrs ["login" "sshd"] (name: let
        unix = config.security.pam.services.${name}.rules.auth.unix;
        faillock = order: control: args: {
          inherit order control;
          args = args ++ ["conf=/etc/security/faillock.conf"];
          modulePath = "${pkgs.pam}/lib/security/pam_faillock.so";
        };
      in {
        rules.auth = {
          faillockPre = faillock 10000 "requisite" ["preauth"];
          unix.control = lib.mkForce "[success=1 default=ignore]";
          faillockFail = (faillock (unix.order + 1) "[default=die]" ["authfail"]) // {inherit (unix) enable;};
          faillockSuccess = (faillock (unix.order + 2) "sufficient" ["authsucc"]) // {inherit (unix) enable;};
        };
        rules.account.faillockCheck = faillock 10000 "required" [];
      });
      environment.etc."security/faillock.conf".text = ''
        deny = 5
        fail_interval = 900
        unlock_time = 600
        audit
      '';
    })
    (lib.mkIf cfg.usbguard.enable {
      services.usbguard = {
        enable = true;
        presentControllerPolicy = "allow";
        presentDevicePolicy = "allow";
        implicitPolicyTarget = "block";
        IPCAllowedUsers = ["root" config.mySystem.primaryUser];
      };
    })
  ];
}
