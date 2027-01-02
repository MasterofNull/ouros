{
  config,
  lib,
  pkgs,
  ...
}: let
  cfg = config.services.ourosWatchd;
  scripts = ../../../scripts;
  cli = "${pkgs.python3}/bin/python3 ${scripts}/ai/ouros-event-watchd";
  commonServiceConfig = {
    Type = "oneshot";
    UMask = "0022";
    StateDirectory = "ouros-watchd";
    NoNewPrivileges = true;
    ProtectSystem = "strict";
    ProtectHome = "read-only";
    PrivateTmp = true;
    RestrictAddressFamilies = ["AF_UNIX" "AF_INET" "AF_INET6"];
    SystemCallFilter = ["@system-service"];
  };
  repoPath = config.mySystem.mcpServers.repoPath or "/home/${config.mySystem.primaryUser}/Documents/ouros";
  queue = "${repoPath}/.agents/attention";
  mcpServerDir = "${../../../ai-stack/mcp-servers}";
  mcpIntegrityBaseline =
    pkgs.runCommand "watchd-baseline.sha256" {
      nativeBuildInputs = [pkgs.findutils];
    } ''
      set -o pipefail
      find "${mcpServerDir}" -type f -name '*.py' -print0 | sort -z | xargs -0 -r sha256sum > "$out"
      test -s "$out"
    '';
  security = {
    path = [
      pkgs.git
      pkgs.ripgrep
      pkgs.audit
      pkgs.crowdsec
      pkgs.natscli
      pkgs.bash
      pkgs.python3
      pkgs.nodejs
      pkgs.jq
      pkgs.util-linux
      pkgs.coreutils
      pkgs.procps
      pkgs.systemd
      pkgs.gnugrep
      pkgs.gnused
      pkgs.gawk
    ];
    environment = {
      OUROS_WATCHD_STATE = "/var/lib/ouros-watchd";
      AQ_ACTIVE_DEFENSE_STATE_DIR = "/var/lib/ouros-watchd/shadow-defense";
      ATTENTION_QUEUE_DIR = "/var/lib/ouros-watchd/shadow-attention";
      AQ_LIB_DIR = "${scripts}/ai/lib";
      MCP_SERVER_DIR = mcpServerDir;
      MCP_INTEGRITY_ALERT_DIR = "/var/lib/ouros-watchd/integrity-alerts";
      MCP_INTEGRITY_BASELINE = mcpIntegrityBaseline;
      ALERT_DIR = "/var/lib/ouros-watchd/alerts";
    };
    unitConfig.OnFailure = "ouros-incident@%n.service";
    serviceConfig =
      commonServiceConfig
      // {
        StateDirectoryMode = "0755";
      };
  };
in {
  options.services.ourosWatchd = {
    enable = lib.mkEnableOption "OuROS event monitoring";
    consolidate = lib.mkEnableOption "run shadow security timers alongside legacy timers";
  };
  config = lib.mkIf cfg.enable {
    systemd.services = {
      "ouros-incident@" = {
        path = [pkgs.natscli];
        environment.OUROS_WATCHD_STATE = "/var/lib/ouros-watchd";
        serviceConfig =
          commonServiceConfig
          // {
            User = "root";
            StateDirectoryMode = "0755";
            ExecStart = "${cli} incident %i";
          };
      };
      ouros-watchd-forwarder = {
        environment = {
          ATTENTION_QUEUE_DIR = queue;
          AQ_LIB_DIR = "${scripts}/ai/lib";
          OUROS_SECURITY_WATCH_STATE = "/var/lib/ouros-security-watch";
          OUROS_WATCHD_STATE = "/var/lib/ouros-watchd";
        };
        serviceConfig =
          commonServiceConfig
          // {
            User = config.mySystem.primaryUser;
            StateDirectory = "ouros-watchd-forwarder";
            ProtectHome = "read-only";
            ReadWritePaths = [queue];
            ExecStart = "${cli} forward";
          };
      };
      ouros-security-watch =
        security
        // {
          environment =
            security.environment
            // {
              OUROS_REPO_ROOT = "${../../../.}";
              OUROS_WATCHD_STATE = "/var/lib/ouros-security-watch";
              AQ_ACTIVE_DEFENSE_STATE_DIR = "/var/lib/ouros-security-watch/shadow-defense";
              ATTENTION_QUEUE_DIR = "/var/lib/ouros-security-watch/shadow-attention";
              MCP_INTEGRITY_ALERT_DIR = "/var/lib/ouros-security-watch/integrity-alerts";
              ALERT_DIR = "/var/lib/ouros-security-watch/alerts";
            };
          serviceConfig =
            security.serviceConfig
            // {
              User = "ai-audit";
              StateDirectory = "ouros-security-watch";
              AmbientCapabilities = ["CAP_SYS_PTRACE"];
              CapabilityBoundingSet = ["CAP_SYS_PTRACE"];
              ExecStart = "${cli} security-sweep --once --hourly";
            };
        };
      ouros-active-defense =
        security
        // {
          environment = security.environment // {OUROS_REPO_ROOT = repoPath;};
          serviceConfig =
            security.serviceConfig
            // {
              User = "root";
              ExecStart = "${cli} security-sweep --once --active-defense";
            };
        };
    };
    systemd.timers = {
      ouros-watchd-forwarder = {
        wantedBy = ["timers.target"];
        timerConfig.OnCalendar = "minutely";
      };
      ouros-active-defense = lib.mkIf cfg.consolidate {
        wantedBy = ["timers.target"];
        timerConfig = {
          OnBootSec = "10s";
          OnUnitActiveSec = "20s";
          AccuracySec = "1s";
        };
      };
      ouros-security-watch = lib.mkIf cfg.consolidate {
        wantedBy = ["timers.target"];
        timerConfig.OnCalendar = "hourly";
      };
    };
  };
}
