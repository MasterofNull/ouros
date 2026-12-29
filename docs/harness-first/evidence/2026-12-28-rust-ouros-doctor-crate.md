## Objective
Local std-only diagnostic reports with redaction.
## Workflow/Session IDs
RUST-3 codex-20261228-174110-5n3hye
## Delegation Decision
Assigned headless implementation.
## Commands Executed
`cargo test -p ouros-doctor`

`cargo clippy -p ouros-doctor --all-targets -- -D warnings`

`cargo fmt --manifest-path crates/ouros-doctor/Cargo.toml -- --check`

`cargo deny --offline check licenses`
## Validation Evidence
```
   Compiling ouros-doctor v0.1.0 (<REPO>/crates/ouros-doctor)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.50s
     Running unittests src/main.rs (target/debug/deps/ouros_doctor-87a4dbcdad26bb13)

running 5 tests
test tests::paths ... ok
test tests::release ... ok
test tests::secrets ... ok
test tests::units ... ok
test tests::json ... ok

test result: ok. 5 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.06s

```
```
    Checking ouros-doctor v0.1.0 (<REPO>/crates/ouros-doctor)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.21s
```
```
No output
```
```
warning[license-not-encountered]: license was not encountered
   ┌─ <REPO>/deny.toml:19:4
   │
19 │   "Apache-2.0",
   │    ━━━━━━━━━━ unmatched license allowance

warning[license-not-encountered]: license was not encountered
   ┌─ <REPO>/deny.toml:20:4
   │
20 │   "Apache-2.0 WITH LLVM-exception",
   │    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ unmatched license allowance

warning[license-not-encountered]: license was not encountered
   ┌─ <REPO>/deny.toml:21:4
   │
21 │   "BSD-2-Clause",
   │    ━━━━━━━━━━━━ unmatched license allowance

warning[license-not-encountered]: license was not encountered
   ┌─ <REPO>/deny.toml:22:4
   │
22 │   "BSD-3-Clause",
   │    ━━━━━━━━━━━━ unmatched license allowance

warning[license-not-encountered]: license was not encountered
   ┌─ <REPO>/deny.toml:23:4
   │
23 │   "ISC",
   │    ━━━ unmatched license allowance

warning[license-not-encountered]: license was not encountered
   ┌─ <REPO>/deny.toml:18:4
   │
18 │   "MIT",
   │    ━━━ unmatched license allowance

warning[license-not-encountered]: license was not encountered
   ┌─ <REPO>/deny.toml:24:4
   │
24 │   "Unicode-3.0",
   │    ━━━━━━━━━━━ unmatched license allowance

licenses ok
```
```
$ cargo test -p ouros-doctor
   Compiling ouros-doctor v0.1.0 (<REPO>/crates/ouros-doctor)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 1.14s
     Running unittests src/main.rs (target/debug/deps/ouros_doctor-87a4dbcdad26bb13)

running 7 tests
test tests::failed_units_distinguishes_empty_output_from_failure ... ok
test tests::paths ... ok
test tests::system_state_preserves_degraded_status ... ok
test tests::release ... ok
test tests::secrets ... ok
test tests::units ... ok
test tests::json ... ok

test result: ok. 7 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.02s

```
```
$ cargo clippy -p ouros-doctor --all-targets -- -D warnings
    Checking ouros-doctor v0.1.0 (<REPO>/crates/ouros-doctor)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.34s
```
```
$ cargo fmt --manifest-path crates/ouros-doctor/Cargo.toml -- --check
```
## Artifacts
Workspace manifest and lockfile, crates/ouros-doctor manifest and main.rs.
## Residual Risk
Redaction targets listed patterns. Systemctl availability varies.
## Rollback Plan
Revert the integrated slice.
## Hint Feedback
Consume loopback addresses as a whole to avoid matching suffixes.
