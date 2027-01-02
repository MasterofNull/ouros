{
  config,
  lib,
  pkgs,
  ...
}: {
  options.mySystem.memoryVault.maintenance.repoPath = lib.mkOption {
    type = lib.types.str;
    default = "%h/Documents/ouros";
    description = "Checkout for maintenance, with systemd specifiers such as %h for the home directory.";
  };
  options.mySystem.memoryVault.maintenance.apply =
    lib.mkEnableOption "apply merged branch and worktree cleanup";
  options.mySystem.memoryVault.maintenance.enable =
    lib.mkEnableOption "weekly vault worktree maintenance";

  config = lib.mkIf config.mySystem.memoryVault.maintenance.enable {
    systemd.user.services.ouros-vault-maintenance = {
      unitConfig.ConditionPathIsDirectory = config.mySystem.memoryVault.maintenance.repoPath;
      path = [pkgs.git pkgs.python3];
      serviceConfig = {
        Type = "oneshot";
        ExecStart = "${../../../scripts/ai/ouros-post-merge-gc} --repo \"${config.mySystem.memoryVault.maintenance.repoPath}\"${lib.optionalString config.mySystem.memoryVault.maintenance.apply " --apply"}";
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
