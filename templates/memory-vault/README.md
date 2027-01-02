# Private memory vault

Use a dedicated private clone. Run ouros-vault-offload init --vault-dir PATH --apply.
Use offload with --source FILE for UTF-8 snapshots. Review the output before adding
--apply. Use --redact for detected credentials. Publish with publish --apply after
checking the upstream. All commands accept --vault-dir PATH and default to dry run.
Use gc-worktrees --repo PATH to preview removal of clean merged detached worktrees.
Protect worktrees with git worktree lock or a .keep file.
