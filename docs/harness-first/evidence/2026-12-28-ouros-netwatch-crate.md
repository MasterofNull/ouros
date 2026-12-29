# NETWATCH-1 Evidence (`crates/ouros-netwatch`)

## Objective
Add `crates/ouros-netwatch`, a pure-`std`, zero-dependency Rust CLI and library crate in the root Cargo workspace for defensive local network egress auditing, eBOM generation, and flagging unusual `/proc` access or non-Nix-store outbound connections.

## Workflow/Session IDs
- Author run: `codex-20261228-232823-7uxnyg`
- Orchestrator: `Simurg@gemini/neon-medium#29ad4a36`

## Delegation Decision
Bounded pure-`std` Rust crate delegated to Codex (`--role implement --mode edit`, Rule 17); independent review via Gemini (`--lanes gemini,sonnet`, Rule 18).

## Commands Executed
- `cargo test -p ouros-netwatch`
- `cargo clippy -p ouros-netwatch --all-targets -- -D warnings`
- `cargo fmt --check`
- `python3 scripts/testing/test-ouros-netwatch-crate.py`
- `bash scripts/governance/tier0.d/check-ci-test-coverage.sh`
- `cargo run --quiet -p ouros-netwatch -- --live-proc --json`

## Validation Evidence
- `cargo test -p ouros-netwatch` — `3 passed; 0 failed` (`missing`, `rules`, `sockets`)
- `cargo clippy -p ouros-netwatch --all-targets -- -D warnings` — exit 0
- `cargo fmt --check` — exit 0
- `python3 scripts/testing/test-ouros-netwatch-crate.py` — PASS
- `bash scripts/governance/tier0.d/check-ci-test-coverage.sh` — PASS
- Live host run (`ouros-netwatch --live-proc --json`): parsed `1,471` live kernel TCP/UDP sockets cleanly (`schema_version: "ouros.netwatch.v1"`).

Round 2 checks

```text
cargo test -p ouros-netwatch
test result: ok. 4 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s
cargo clippy -p ouros-netwatch --all-targets -- -D warnings
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.36s
cargo fmt -p ouros-netwatch --check
bash scripts/governance/tier0.d/check-ci-test-coverage.sh
[tier0.d/check-ci-test-coverage] PASS (1028 tests: 940 declared, 88 exempt)
python3 scripts/testing/test-ouros-netwatch-crate.py
PASS (4/4 Cargo tests + OpenSnitch eBOM smoke + explicit missing --tetragon-log fail-closed)
```

Formatting, Clippy, Rust tests, CI coverage, and the updated Python integration test (verifying both OpenSnitch eBOM parsing and fail-closed exit 1 on an explicit missing `--tetragon-log`) all passed.

## Rollback Plan
Remove `"crates/ouros-netwatch"` from `Cargo.toml`, restore `Cargo.lock`, archive `crates/ouros-netwatch/` and `scripts/testing/test-ouros-netwatch-crate.py`, and remove its entry from `config/ci-checks.json`.

## Residual Risk
Low: pure-`std` crate with zero external dependencies. `/proc/net/{tcp,udp}` fallback lacks binary attribution until Cilium Tetragon or OpenSnitch JSONL logs are enabled (`NETWATCH-2`).

## Hint Feedback
Followed `crates/ouros-alerts` and `crates/ouros-doctor` zero-dep pure-`std` workspace conventions.
