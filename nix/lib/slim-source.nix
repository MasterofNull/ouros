# Match repository-relative paths so similarly named runtime files survive.
{lib}: root: let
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
    filter = path: _type:
      baseNameOf path != ".git"
      && !(builtins.elem (lib.removePrefix "${toString root}/" (toString path)) excluded);
  }
