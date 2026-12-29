# sorograft web

**Check a Soroban contract upgrade in your browser.** Drop in the build that is deployed and the build that will replace it, or fetch them by contract ID. sorograft web tells you whether the upgrade breaks data already in storage, existing callers, error handling or event consumers.

It runs the [sorograft](https://github.com/sorograft-labs/sorograft) checks, compiled to WebAssembly, entirely in the page. Files never leave your machine. It complements stellar-cli and the Stellar Lab and replaces neither: they build, deploy and invoke contracts, and sorograft answers *is this upgrade safe?* before you call `update_current_contract_wasm`.

[![CI](https://github.com/sorograft-labs/sorograft-web/actions/workflows/ci.yml/badge.svg)](https://github.com/sorograft-labs/sorograft-web/actions/workflows/ci.yml)
[![Malware guard](https://github.com/sorograft-labs/sorograft-web/actions/workflows/malware-guard.yml/badge.svg)](https://github.com/sorograft-labs/sorograft-web/actions/workflows/malware-guard.yml)
[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)

## Quickstart

You need Rust 1.91+ (with the `wasm32-unknown-unknown` target) and Node 22+.

```sh
git clone https://github.com/sorograft-labs/sorograft-web && cd sorograft-web
rustup target add wasm32-unknown-unknown
npm ci --ignore-scripts
npm run engine      # builds engine/ to web/public/sorograft.wasm
npm run dev         # http://localhost:5173
```

Open `http://localhost:5173/#example=breaking` to see a report straight away. The example vault contracts are in `fixtures/`.

## How it works

```
 browser ─────────────────────────────────────────────────────────────────────
   web/src/main.ts ── file or contract ID ──┐
                                            │ contract ID
                                            ▼
                         web/src/rpc.ts ── getLedgerEntries ──► Stellar RPC (you choose)
                                            │  instance → wasm hash → code
                                            ▼
   sorograft.wasm (engine/) ◄── two wasm builds
     sg_check / sg_inspect: the sorograft library, unchanged
     sg_instance_key / sg_code_key / sg_code_wasm: ledger keys and decoding
                                            │ JSON report
                                            ▼
   web/src/render.ts ── verdict + findings table (textContent only)
```

The engine is a plain C-ABI WebAssembly module, about 330 KB. It needs no wasm-bindgen and no Stellar JavaScript SDK, so the page loads exactly two npm packages at build time (Vite and TypeScript) and none at runtime.

| Module | Code | What it does |
|---|---|---|
| `engine` | `engine/` | sorograft compiled for the browser; ledger-key helpers for RPC |
| `rpc` | `web/src/rpc.ts` | Fetches a deployed contract's wasm over Stellar RPC |
| `ui` | `web/index.html`, `web/src/main.ts`, `web/src/style.css` | Inputs, drag and drop, examples, state |
| `report` | `web/src/render.ts` | Verdict banner and findings table |
| `dx` | `docs/`, `scripts/`, `fixtures/`, `.github/` | Docs, CI, deploy, example contracts |

## Configuration

| Setting | Where | Default |
|---|---|---|
| Network | the dropdown under each input | Testnet (`https://soroban-testnet.stellar.org`) |
| Custom RPC URL | "Custom RPC URL" in the dropdown | any Stellar RPC that allows browser (CORS) requests |
| Show additions | checkbox above the report | off |
| Deep link to an example | `#example=safe` or `#example=breaking` | — |

Mainnet needs a custom RPC URL from a provider; see [docs/configuration.md](docs/configuration.md).

## Docs

[Install](docs/install.md) · [Configuration](docs/configuration.md) · [Troubleshooting](docs/troubleshooting.md) · [Embedding the engine](docs/embedding.md) · modules: [engine](docs/modules/engine.md), [rpc](docs/modules/rpc.md), [ui](docs/modules/ui.md), [report](docs/modules/report.md), [dx](docs/modules/dx.md). The rules themselves are documented in sorograft's [rules.md](https://github.com/sorograft-labs/sorograft/blob/main/docs/rules.md).

## Contributing

Part of the [Stellar Wave](https://www.drips.network/wave/stellar) program on Drips. Every task is a scoped issue in [ISSUES.md](ISSUES.md). Read [CONTRIBUTING.md](CONTRIBUTING.md), comment on an issue to claim it, and wait to be assigned.

## License

[Apache-2.0](LICENSE)
