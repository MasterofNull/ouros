# ouros-alerts

```text
$ cargo fmt --check -p ouros-alerts
```

```text
$ cargo clippy -p ouros-alerts --all-targets -- -D warnings
    Checking ouros-alerts v0.1.0 (/home/hyperd/Documents/ouros/.agents/delegation/worktrees/codex-20261228-123153-eo91vq/crates/ouros-alerts)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.60s
```

```text
$ cargo test -p ouros-alerts --offline
   Compiling ouros-alerts v0.1.0 (/home/hyperd/Documents/ouros/.agents/delegation/worktrees/codex-20261228-123153-eo91vq/crates/ouros-alerts)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.05s
     Running unittests src/main.rs (target/debug/deps/ouros_alerts-7ebc126b8e35c1be)

running 7 tests
test tests::count ... ok
test tests::help ... ok
test tests::expired_pending ... ok
test tests::json ... ok
test tests::missing ... ok
test tests::malformed ... ok
test tests::severity ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

```

```text
$ cargo deny --offline check licenses
warning[license-not-encountered]: license was not encountered
   ┌─ /home/hyperd/Documents/ouros/.agents/delegation/worktrees/codex-20261228-123153-eo91vq/deny.toml:19:4
   │
19 │   "Apache-2.0",
   │    ━━━━━━━━━━ unmatched license allowance

warning[license-not-encountered]: license was not encountered
   ┌─ /home/hyperd/Documents/ouros/.agents/delegation/worktrees/codex-20261228-123153-eo91vq/deny.toml:20:4
   │
20 │   "Apache-2.0 WITH LLVM-exception",
   │    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ unmatched license allowance

warning[license-not-encountered]: license was not encountered
   ┌─ /home/hyperd/Documents/ouros/.agents/delegation/worktrees/codex-20261228-123153-eo91vq/deny.toml:21:4
   │
21 │   "BSD-2-Clause",
   │    ━━━━━━━━━━━━ unmatched license allowance

warning[license-not-encountered]: license was not encountered
   ┌─ /home/hyperd/Documents/ouros/.agents/delegation/worktrees/codex-20261228-123153-eo91vq/deny.toml:22:4
   │
22 │   "BSD-3-Clause",
   │    ━━━━━━━━━━━━ unmatched license allowance

warning[license-not-encountered]: license was not encountered
   ┌─ /home/hyperd/Documents/ouros/.agents/delegation/worktrees/codex-20261228-123153-eo91vq/deny.toml:23:4
   │
23 │   "ISC",
   │    ━━━ unmatched license allowance

warning[license-not-encountered]: license was not encountered
   ┌─ /home/hyperd/Documents/ouros/.agents/delegation/worktrees/codex-20261228-123153-eo91vq/deny.toml:18:4
   │
18 │   "MIT",
   │    ━━━ unmatched license allowance

warning[license-not-encountered]: license was not encountered
   ┌─ /home/hyperd/Documents/ouros/.agents/delegation/worktrees/codex-20261228-123153-eo91vq/deny.toml:24:4
   │
24 │   "Unicode-3.0",
   │    ━━━━━━━━━━━ unmatched license allowance

licenses ok
```
