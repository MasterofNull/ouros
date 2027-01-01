{
  config,
  lib,
  pkgs,
  ...
}: {
  options.mySystem.memoryVault.maintenance.enable =
    lib.mkEnableOption "weekly vault worktree maintenance preview";

  config = lib.mkIf config.mySystem.memoryVault.maintenance.enable {
    systemd.user.services.ouros-vault-maintenance = {
      path = [pkgs.git pkgs.python3];
      serviceConfig = {
        Type = "oneshot";
        ExecStart = "${../../scripts/git/ouros-post-merge-gc} --repo %h/Documents/ouros";
      };
    };
    systemd.user.timers.ouros-vault-maintenance = {
      wantedBy = ["timers.target"];
      timerConfig = {
        OnCalendar = "weekly";
        Persistent = true;
      };
    };
  };
}
