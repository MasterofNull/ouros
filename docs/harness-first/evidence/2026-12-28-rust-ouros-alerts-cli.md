# ouros-alerts

Offline verification. JSON returns an array as requested.

```text
$ cargo fmt --check -p ouros-alerts
```

```text
$ cargo clippy -p ouros-alerts --all-targets -- -D warnings
    Checking ouros-alerts v0.1.0 (/home/hyperd/Documents/ouros/.agents/delegation/worktrees/codex-20261228-114744-11jl4n/crates/ouros-alerts)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.24s
```

```text
$ cargo test -p ouros-alerts
   Compiling ouros-alerts v0.1.0 (/home/hyperd/Documents/ouros/.agents/delegation/worktrees/codex-20261228-114744-11jl4n/crates/ouros-alerts)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.59s
     Running unittests src/main.rs (target/debug/deps/ouros_alerts-7ebc126b8e35c1be)

running 6 tests
test tests::help ... ok
test tests::count ... ok
test tests::missing ... ok
test tests::json ... ok
test tests::malformed ... ok
test tests::severity ... ok

test result: ok. 6 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

```
