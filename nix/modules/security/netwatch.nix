{
  config,
  lib,
  pkgs,
  ...
}: let
  cfg = config.mySystem.security.netwatch;
  procGroup = config.users.groups.proc;
  ouros-netwatch = pkgs.stdenv.mkDerivation {
    pname = "ouros-netwatch";
    version = "0.1.0";
    src = ../../../crates/ouros-netwatch;
    nativeBuildInputs = [pkgs.rustc];
    buildPhase = ''
      rustc --edition=2021 -O --crate-name ouros_netwatch --crate-type rlib src/lib.rs
      rustc --edition=2021 -O --extern ouros_netwatch=libouros_netwatch.rlib src/main.rs -o ouros-netwatch
    '';
    installPhase = ''
      install -Dm755 ouros-netwatch "$out/bin/ouros-netwatch"
    '';
  };
in {
  options.mySystem.security.netwatch = {
    package = lib.mkOption {
      type = lib.types.package;
      default = ouros-netwatch;
      readOnly = true;
      description = "Netwatch egress inspection CLI.";
    };
    enable = lib.mkEnableOption "Netwatch egress and procfs auditing";
    enableOpenSnitch = lib.mkEnableOption "OpenSnitch eBPF monitoring";
    hideProcPid = lib.mkEnableOption "hide other users' processes in procfs";
  };

  config = lib.mkMerge [
    {environment.systemPackages = [ouros-netwatch];}
    (lib.mkIf cfg.enable {
      mySystem.security.tetragon.enable = lib.mkDefault true;
      environment.etc."tetragon/tetragon.tp.d/ouros-netwatch-egress.yaml".text = ''
        apiVersion: cilium.io/v1alpha1
        kind: TracingPolicy
        metadata:
          name: ouros-netwatch-egress
        spec:
          kprobes:
            - call: tcp_connect
              syscall: false
              args:
                - {index: 0, type: sock}
            - call: udp_sendmsg
              syscall: false
              args:
                - {index: 0, type: sock}
            - call: security_file_open
              syscall: false
              args:
                - {index: 0, type: file}
              selectors:
                - matchArgs:
                    - index: 0
                      operator: Prefix
                      values: ["/proc/"]
                  matchActions:
                    - action: Post
      '';

      services.opensnitch = lib.mkIf cfg.enableOpenSnitch {
        enable = true;
        settings = {
          ProcMonitorMethod = "ebpf";
          DefaultAction = "allow";
        };
      };

      assertions = [
        {
          assertion = !cfg.hideProcPid || procGroup.gid != null;
          message = "Netwatch hideProcPid requires a numeric users.groups.proc.gid.";
        }
      ];
      systemd.services.tetragon.serviceConfig.SupplementaryGroups =
        lib.mkIf cfg.hideProcPid (lib.mkAfter ["proc"]);

      users.groups.proc = lib.mkIf cfg.hideProcPid {
        gid = lib.mkDefault 39020;
      };
      boot.specialFileSystems."/proc".options = lib.mkIf cfg.hideProcPid (lib.mkAfter [
        "hidepid=2"
        "gid=${lib.optionalString (procGroup.gid != null) (toString procGroup.gid)}"
      ]);
    })
  ];
}
