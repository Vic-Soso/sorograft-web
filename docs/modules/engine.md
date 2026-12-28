# Module: engine

**Code:** `engine/`. **Label:** `module:engine`

A Rust `cdylib` built for `wasm32-unknown-unknown`. It depends on the sorograft library at a pinned commit (`engine/Cargo.toml`), and adds no rules of its own: checks belong in sorograft, so the CLI and the web app always agree.

Calling convention (see the top of `engine/src/lib.rs`): JS allocates with `sg_alloc`, copies its input, calls a function, and reads the result from `sg_out`. A non-negative return is the result length; a negative return `-n` is an `n`-byte error message.

| Export | Input | Output |
|---|---|---|
| `sg_check` | two wasm builds | sorograft JSON report |
| `sg_inspect` | one wasm | the `Interface` as JSON |
| `sg_instance_key` | contract ID (`C...`) | base64 `LedgerKey` of its instance |
| `sg_code_key` | base64 instance `LedgerEntryData` | base64 `LedgerKey` of its code |
| `sg_code_wasm` | base64 code `LedgerEntryData` | the wasm bytes |

Each export wraps a plain Rust function (`check`, `inspect`, `instance_key`, `code_key`, `code_wasm`) with native unit tests.

`inspect` adds `spec_shaking` to the interface JSON: `"references"` (soroban-sdk 30 and later), `"markers"` or `"none"`, from soroban-spec's `shaking::model_for_meta`. When either build may be shaken, the report says that types no function uses can't be checked and links to sorograft's limitations page.

`check_specs(old_b64, new_b64)` (`engine.checkSpecs` in JS) compares two contract specs given as base64 XDR, the form explorers and `stellar contract info interface --output xdr-base64` print, when you don't have the wasm. Without a wasm the soroban-sdk version is unknown, so struct rules assume strict decoding and may report as breaking a change that soroban-sdk 29+ would read safely.

Every public function has a short example in its rustdoc, run by `cargo test` as a doc test. `cargo doc --manifest-path engine/Cargo.toml --open` shows them.

To use the engine outside this app, see [Embedding the engine](../embedding.md).

`explain(rule)` (`engine.explain`) returns a rule's section of sorograft's docs/rules.md, compiled in from the pinned sorograft commit.
