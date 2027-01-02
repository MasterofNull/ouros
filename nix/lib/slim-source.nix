# Match repository-relative paths so similarly named runtime files survive.
{lib}: {
  root,
  excludedTop,
}: let
  excluded = [
    "archive"
    "docs/archive"
    ".agent/archive"
    ".agents/archive"
    ".agents/delegation"
    ".reports"
    ".understand-anything/knowledge-graph.json"
  ];
in
  lib.cleanSourceWith {
    src = root;
    name = "aqos-repo-snapshot";
    filter = path: _type: let
      rel = lib.removePrefix (toString root + "/") (toString path);
    in
      !(builtins.elem (builtins.head (lib.splitString "/" rel)) excludedTop)
      && !(builtins.elem rel excluded)
      && !(lib.hasSuffix "__pycache__" rel);
  }
