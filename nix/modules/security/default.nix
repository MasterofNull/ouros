{...}: {
  imports = [
    ./hardening-baseline.nix
    ./netwatch.nix
    ./tetragon-ebpf.nix
  ];
}
