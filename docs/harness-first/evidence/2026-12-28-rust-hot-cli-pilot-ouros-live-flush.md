# Rust live flush pilot

Rust 2021, std only. Live probes require OUROS_DASHBOARD_PORT and OUROS_HYBRID_PORT. HTTP validation checks object or array delimiters only. Chunked bodies and retries remain pending.

```text
$ cargo fmt --check -p ouros-live-flush
```

```text
$ cargo clippy -p ouros-live-flush --all-targets -- -D warnings
    Checking ouros-live-flush v0.1.0 (/home/hyperd/Documents/ouros/.agents/delegation/worktrees/codex-20261228-095919-p741uj/crates/ouros-live-flush)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.26s
```

```text
$ cargo test -p ouros-live-flush
   Compiling ouros-live-flush v0.1.0 (/home/hyperd/Documents/ouros/.agents/delegation/worktrees/codex-20261228-095919-p741uj/crates/ouros-live-flush)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.62s
     Running unittests src/main.rs (target/debug/deps/ouros_live_flush-0b39911789e7f780)

running 4 tests
test tests::escape ... ok
test tests::flags ... ok
test tests::missing ... ok
test tests::planned ... ok

test result: ok. 4 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

```

```text
$ cargo run -p ouros-live-flush -- --dry-run --json
   Compiling ouros-live-flush v0.1.0 (/home/hyperd/Documents/ouros/.agents/delegation/worktrees/codex-20261228-095919-p741uj/crates/ouros-live-flush)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 1.03s
     Running `target/debug/ouros-live-flush --dry-run --json`
{"ok": true, "dry_run": true, "checks": {"ouros-utcp-export": "planned", "ouros-grade --help": "planned", "ouros-release-attest --help": "planned", "ouros-vm verify --list-host-tests": "planned", "ouros-tracker --help": "planned", "ouros-provision --help": "planned", "GET /.well-known/utcp.json": "planned", "GET /api/grade": "planned", "GET /api/health/layered": "planned", "POST /memory/recall": "planned", "systemctl --failed": "planned"}}
```

Parsed dry-run output matched the Python reference.
