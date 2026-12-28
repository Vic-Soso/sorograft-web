# Contributing to sorograft web

Part of the [Stellar Wave](https://www.drips.network/wave/stellar) program on Drips. Every task is a scoped issue in [ISSUES.md](ISSUES.md), split across five modules so several people can work at once.

Everyone taking part is expected to follow the [Code of Conduct](CODE_OF_CONDUCT.md).

## Setup

```sh
git clone https://github.com/<you>/sorograft-web && cd sorograft-web
rustup target add wasm32-unknown-unknown
npm ci --ignore-scripts
npm run engine
npm run dev
```

Checks to run before pushing:

```sh
npm run build                                       # type-check + build
node scripts/smoke.mjs dist/sorograft.wasm fixtures  # engine verdicts
cd engine && cargo fmt && cargo clippy --all-targets -- -D warnings && cargo test
```

## Claiming an issue

1. Pick an open issue from [ISSUES.md](ISSUES.md). New here? Try [`good first issue`](https://github.com/sorograft-labs/sorograft-web/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22).
2. **Comment to claim it and wait until you are assigned.** Unassigned PRs may be closed.
3. **One PR per issue**, with `Closes #N` in the description.
4. If an issue says it overlaps another, read both and say in the PR how you handled it.

## Module map

| Module | Paths | Label |
|---|---|---|
| 1 — Engine | `engine/` | `module:engine` |
| 2 — RPC | `web/src/rpc.ts` | `module:rpc` |
| 3 — UI | `web/index.html`, `web/src/main.ts`, `web/src/style.css` | `module:ui` |
| 4 — Report | `web/src/render.ts` | `module:report` |
| 5 — DX | `docs/`, `scripts/`, `fixtures/`, `.github/` | `module:dx` |

Start PR titles with the module: `ui: ...`.

## Ground rules

- **Rules belong in sorograft, not here.** If the verdict should change, open an issue on [sorograft](https://github.com/sorograft-labs/sorograft). The engine only wraps the library.
- **No runtime dependencies.** The page ships its own small code and the engine. A new dev dependency needs a reason in the PR.
- **Untrusted text uses `textContent`.** Contract specs, file names and RPC replies are untrusted. Never use `innerHTML` with them.
- **Visual changes** need screenshots in light and dark, and at phone width (no horizontal page scroll).

## Security

Read [SECURITY.md](SECURITY.md). Keep PRs to the files the issue needs; never add editor config, install scripts, or binaries outside `fixtures/`.

## Bumping sorograft

The engine pins sorograft by commit in `engine/Cargo.toml`. A weekly workflow opens an issue when sorograft's `main` moves past it (see [docs/modules/dx.md](docs/modules/dx.md#keeping-sorograft-current)). To bump: set the new 40-character `rev`, run `cargo update --manifest-path engine/Cargo.toml -p sorograft`, check sorograft's CHANGELOG for report changes, and update `web/src/engine.ts` types if the JSON changed. The malware guard only accepts sorograft pinned by a full `rev`.
