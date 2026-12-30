{
  config,
  lib,
  pkgs,
  ...
}: {
  options.mySystem.ai.copilot.enable = lib.mkEnableOption "optional GitHub Copilot CLI and language server";

  config = lib.mkIf config.mySystem.ai.copilot.enable {
    environment.systemPackages = [
      pkgs.github-copilot-cli
      pkgs.copilot-language-server
    ];
  };
}
