# FA-1 Rust invariants

## Objective

Check scheduling and socket parsing with deterministic, dependency-free tests.

## Workflow/Session IDs

FA-1

## Delegation Decision

The delegated slice covers both Rust crates and this evidence.

## Commands Executed

```sh
cargo clippy --workspace --all-targets -- -D warnings
cargo test --manifest-path crates/ouros-tickets/Cargo.toml
cargo test --manifest-path crates/ouros-netwatch/Cargo.toml
bash scripts/governance/tier0.d/check-sterility-leak-guard.sh --pre-commit
git diff --cached --check
```

## Validation Evidence

```
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.02s
```

Verbatim test output from the first test group through the final result for each crate.

```
running 3 tests
test tests::codec ... ok
test tests::scheduling ... ok
test tests::cli ... ok

test result: ok. 3 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.01s

     Running unittests src/main.rs (target/debug/deps/ouros_tickets-19f35e0d3e013043)

running 0 tests

test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

     Running tests/invariants.rs (target/debug/deps/invariants-be0510aee7ab4c75)

running 1 test
test randomized_dags ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 5.20s

   Doc-tests ouros_tickets

running 0 tests

test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s
```

```
running 5 tests
test missing ... ok
test hardened ... ok
test sockets ... ok
test review_cases ... ok
test rules ... ok

test result: ok. 5 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

     Running unittests src/main.rs (target/debug/deps/ouros_netwatch-3d8562539ddb9c62)

running 1 test
test invariants::malformed_proc_net ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.01s

   Doc-tests ouros_netwatch

running 0 tests

test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s
```

```
[tier0.d/check-sterility-leak-guard] PASS
```

The staged diff check produced no output.

## Rollback Plan

Revert the test additions and shared flow formatter together with this evidence.

## Residual Risk

The 200 graphs and 1,400 socket inputs sample finite cases. The ticket fixtures persist in the system temporary directory.

## Hint Feedback

Seed 42 reproduces both input sequences.
