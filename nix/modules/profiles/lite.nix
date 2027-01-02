# Opt in by importing on a minimal host.
{
  config,
  lib,
  pkgs,
  ...
}: let
  cfg = config.mySystem;
in {
  assertions = [
    {
      assertion = cfg.hardware.systemRamGb >= 12 && cfg.hardware.systemRamGb <= 16;
      message = "lite requires a declared RAM tier of 12–16 GB.";
    }
  ];

  mySystem = {
    secrets.enable = lib.mkDefault true;
    localhostIsolation.enable = lib.mkDefault true;
    roles.aiStack.enable = lib.mkOverride 900 true;
    aiStack.llamaCpp.enable = lib.mkDefault true;
    aiStack.leaseSigningAuthority.enable = lib.mkDefault true;
    aiStack.revocationEpochAuthority.enable = lib.mkDefault true;
    roles.server.enable = lib.mkDefault false;
    roles.virtualization.enable = lib.mkDefault false;
    roles.gaming.enable = lib.mkDefault false;
    roles.desktop.enable = lib.mkDefault false;
    autoUpdate.enable = lib.mkDefault false;
    deployment.mainSync.enable = lib.mkDefault false;
    deployment.ledgerSync.enable = lib.mkDefault false;
    mcpServers.enable = lib.mkDefault false;
    mcpServers.postgres.enable = lib.mkDefault false;
    aiStack.backend = lib.mkDefault "llamacpp";
    aiStack.llamaCpp.parallel = lib.mkDefault 1;
    aiStack.llamaCpp.gpuLayers = lib.mkDefault 0;
    aiStack.switchboard.defaultProvider = lib.mkDefault "local";
    aiStack.switchboard.remoteUrl = lib.mkDefault null;
  };

  services.postgresql.enable = lib.mkDefault false;
  services.qdrant.enable = lib.mkDefault false;
  networking.firewall.enable = lib.mkDefault true;
  security.apparmor.enable = lib.mkDefault true;
  environment.systemPackages = [
    pkgs.git
    pkgs.jq
    pkgs.curl
  ];
}
