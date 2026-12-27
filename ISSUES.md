# Issues

62 scoped issues, grouped by module and tagged **trivial** / **medium** / **high** by implementation effort, not importance.

Every issue says what is true today (naming real files and functions in this repository), what to change, and how a reviewer knows it is done.

**All of them are filed as [GitHub issues](https://github.com/sorograft-labs/sorograft-web/issues) with the same numbers.** This file is the readable index; claiming, assignment and discussion happen on GitHub. Read [CONTRIBUTING.md](CONTRIBUTING.md) first.

## Where to start

New here? These are small and have an obvious finished state: [#1](https://github.com/sorograft-labs/sorograft-web/issues/1), [#2](https://github.com/sorograft-labs/sorograft-web/issues/2), [#14](https://github.com/sorograft-labs/sorograft-web/issues/14), [#15](https://github.com/sorograft-labs/sorograft-web/issues/15), [#26](https://github.com/sorograft-labs/sorograft-web/issues/26), [#27](https://github.com/sorograft-labs/sorograft-web/issues/27), [#39](https://github.com/sorograft-labs/sorograft-web/issues/39), [#40](https://github.com/sorograft-labs/sorograft-web/issues/40), [#52](https://github.com/sorograft-labs/sorograft-web/issues/52), [#53](https://github.com/sorograft-labs/sorograft-web/issues/53).

Biggest impact: **#17** and **#7**.

| Module | Issues | trivial | medium | high |
|---|---|---|---|---|
| Module 1 — Engine (`engine/`) | 1–13 | 7 | 5 | 1 |
| Module 2 — RPC (`web/src/rpc.ts`) | 14–25 | 6 | 5 | 1 |
| Module 3 — UI (`web/index.html, web/src/main.ts, web/src/style.css`) | 26–38 | 8 | 4 | 1 |
| Module 4 — Report (`web/src/render.ts`) | 39–51 | 7 | 5 | 1 |
| Module 5 — DX, CI & docs (`docs/, scripts/, fixtures/, .github/`) | 52–62 | 6 | 4 | 1 |

## Module 1 — Engine

Paths: `engine/` · label `module:engine`

### trivial

- **[#1](https://github.com/sorograft-labs/sorograft-web/issues/1) Export the engine and sorograft versions** (enhancement · good first issue). The page cannot tell which sorograft commit its engine was built from (`rev` in `engine/Cargo.toml`), so a user reporting a wrong verdict can't say which rules they ran.
- **[#2](https://github.com/sorograft-labs/sorograft-web/issues/2) Return the markdown report too** (enhancement · good first issue). `check` in `engine/src/lib.rs` returns only JSON. sorograft already renders Markdown (`sorograft::report::markdown`), which users want to paste into PRs.
- **[#4](https://github.com/sorograft-labs/sorograft-web/issues/4) Bound the size of inputs to `sg_check`** (bug). `sg_alloc` allocates whatever length JS asks for. A huge dropped file makes the tab allocate it twice (JS buffer plus engine copy).
- **[#6](https://github.com/sorograft-labs/sorograft-web/issues/6) Add rustdoc examples for each exported function** (enhancement). The calling convention is documented at the top of `engine/src/lib.rs`, but `check`, `inspect`, `instance_key`, `code_key` and `code_wasm` have one-line docs.
- **[#8](https://github.com/sorograft-labs/sorograft-web/issues/8) Report which spec-shaking model a build uses** (enhancement). Users don't know whether types they expect were shaken out of the spec (see sorograft's limitations doc).
- **[#10](https://github.com/sorograft-labs/sorograft-web/issues/10) Bump sorograft automatically** (enhancement). `engine/Cargo.toml` pins sorograft by commit; nothing tells us when sorograft main moves.
- **[#12](https://github.com/sorograft-labs/sorograft-web/issues/12) Make error messages say which input failed** (bug). `inspect` errors don't say which build failed, so the page can only show a generic message.

### medium

- **[#3](https://github.com/sorograft-labs/sorograft-web/issues/3) Shrink the engine below 250 KB** (enhancement). `sorograft.wasm` is about 330 KB. clap is pulled in through sorograft's dependencies although the engine never parses arguments.
- **[#5](https://github.com/sorograft-labs/sorograft-web/issues/5) Decode the contract instance storage for display** (enhancement). `code_key` reads the instance entry only to find the wasm hash. The instance also holds the contract's instance storage, which would show users what's actually stored (e.g. a `Config` map).
- **[#9](https://github.com/sorograft-labs/sorograft-web/issues/9) Accept a base64 contract spec instead of a wasm** (enhancement). Explorers and `stellar contract info interface --output xdr-base64` give a spec without the wasm.
- **[#11](https://github.com/sorograft-labs/sorograft-web/issues/11) Run the engine in a Web Worker** (enhancement). Checks run on the main thread. A large contract freezes the page for a moment.
- **[#13](https://github.com/sorograft-labs/sorograft-web/issues/13) Native benchmark for engine size and speed** (enhancement). There is no record of engine size or check time, so regressions go unnoticed.

### high

- **[#7](https://github.com/sorograft-labs/sorograft-web/issues/7) Compare a contract's live storage against the new types** (enhancement). The page checks whether stored values *could* decode. With the instance entry already fetched, it could check whether the values actually stored *do* decode with the new build's types.

## Module 2 — RPC

Paths: `web/src/rpc.ts` · label `module:rpc`

### trivial

- **[#14](https://github.com/sorograft-labs/sorograft-web/issues/14) Add a timeout to RPC calls** (enhancement · good first issue). `getLedgerEntry` in `web/src/rpc.ts` waits forever on a slow server.
- **[#15](https://github.com/sorograft-labs/sorograft-web/issues/15) Validate the custom RPC URL before fetching** (enhancement · good first issue). A typo in the custom RPC field (`web/index.html`, `#old-rpc`) produces a generic fetch error.
- **[#18](https://github.com/sorograft-labs/sorograft-web/issues/18) Remember the last custom RPC URL** (enhancement). The custom URL has to be retyped on every visit.
- **[#20](https://github.com/sorograft-labs/sorograft-web/issues/20) Show the wasm hash after fetching** (enhancement). After a fetch the status shows only the shortened contract ID; the wasm hash, which identifies the build, is hidden.
- **[#22](https://github.com/sorograft-labs/sorograft-web/issues/22) Trim and normalise contract IDs** (bug). Pasting an ID with a trailing newline or in lowercase gives `is not a contract ID`.
- **[#24](https://github.com/sorograft-labs/sorograft-web/issues/24) Show which RPC answered** (enhancement). With a custom URL users can't confirm which server they actually queried.

### medium

- **[#16](https://github.com/sorograft-labs/sorograft-web/issues/16) Fetch the code by wasm hash** (enhancement). Upgrade proposals reference the new code by its hash (installed before the upgrade call). The page can only fetch by contract ID.
- **[#19](https://github.com/sorograft-labs/sorograft-web/issues/19) Add futurenet and a provider picker for mainnet** (enhancement). `NETWORKS` in `rpc.ts` has testnet only. Mainnet users must know a provider URL.
- **[#21](https://github.com/sorograft-labs/sorograft-web/issues/21) Fetch both sides from one contract's history** (enhancement). A common question is "is the upgrade this contract just did safe?". The old wasm hash is in the contract's history, not its current state.
- **[#23](https://github.com/sorograft-labs/sorograft-web/issues/23) Retry once on transient RPC errors** (enhancement). A 429 or 503 from the RPC fails the fetch immediately.
- **[#25](https://github.com/sorograft-labs/sorograft-web/issues/25) Test rpc.ts with recorded responses** (enhancement). `rpc.ts` has no tests; its error mapping is only checked by hand.

### high

- **[#17](https://github.com/sorograft-labs/sorograft-web/issues/17) Restore-aware fetching: explain archived entries** (enhancement). When the instance or code entry is archived, `getLedgerEntries` returns nothing and the page says "not found". Users can't tell archived from wrong network.

## Module 3 — UI

Paths: `web/index.html, web/src/main.ts, web/src/style.css` · label `module:ui`

### trivial

- **[#26](https://github.com/sorograft-labs/sorograft-web/issues/26) Add a light/dark theme toggle** (enhancement · good first issue). `style.css` follows the system theme and already supports `[data-theme]`, but there's no control to switch.
- **[#27](https://github.com/sorograft-labs/sorograft-web/issues/27) Swap the deployed and new builds** (enhancement · good first issue). If a user loads the builds the wrong way round, they have to reload both.
- **[#28](https://github.com/sorograft-labs/sorograft-web/issues/28) Clear a loaded build** (enhancement). There's no way to unload a build once set.
- **[#30](https://github.com/sorograft-labs/sorograft-web/issues/30) Keyboard and screen-reader pass** (enhancement). The drop zones are labels wrapping hidden inputs; focus styling exists but hasn't been checked with a screen reader.
- **[#32](https://github.com/sorograft-labs/sorograft-web/issues/32) Show a loading state while the engine loads** (enhancement). On a slow connection nothing indicates the engine is still loading; example buttons appear to do nothing.
- **[#33](https://github.com/sorograft-labs/sorograft-web/issues/33) Reject non-wasm files early** (bug). Dropping a PNG shows the engine's parser error.
- **[#35](https://github.com/sorograft-labs/sorograft-web/issues/35) Add favicon and social preview** (enhancement). The page has no favicon or Open Graph tags, so shared links look bare.
- **[#37](https://github.com/sorograft-labs/sorograft-web/issues/37) Explain the verdict levels in the page** (enhancement). The page shows "breaking", "warning", "info" without explaining them.

### medium

- **[#29](https://github.com/sorograft-labs/sorograft-web/issues/29) Shareable links for fetched contracts** (enhancement). A report for two contract IDs can't be shared; the other person has to retype both.
- **[#31](https://github.com/sorograft-labs/sorograft-web/issues/31) Show each build's interface side by side** (enhancement). The page shows findings but not what each build contains. `engine.inspect` already returns it.
- **[#34](https://github.com/sorograft-labs/sorograft-web/issues/34) Make it installable as a PWA that works offline** (enhancement). The page is static and needs no server, so it could work offline, but it doesn't register a service worker.
- **[#36](https://github.com/sorograft-labs/sorograft-web/issues/36) Paste a wasm as base64** (enhancement). Some tools give the wasm as base64 text, not a file.

### high

- **[#38](https://github.com/sorograft-labs/sorograft-web/issues/38) Batch mode: check many contract pairs at once** (enhancement). Teams upgrading several contracts (a protocol with a pool, a factory and a token) check them one pair at a time.

## Module 4 — Report

Paths: `web/src/render.ts` · label `module:report`

### trivial

- **[#39](https://github.com/sorograft-labs/sorograft-web/issues/39) Filter findings by severity** (enhancement · good first issue). `renderReport` in `web/src/render.ts` has one toggle (show additions). Long reports need per-severity filters.
- **[#40](https://github.com/sorograft-labs/sorograft-web/issues/40) Copy the report as Markdown** (enhancement · good first issue). Users paste results into PRs; today they can only download JSON.
- **[#42](https://github.com/sorograft-labs/sorograft-web/issues/42) Expand a finding to show the rule explanation** (enhancement). Each rule links to GitHub; reading it means leaving the page.
- **[#44](https://github.com/sorograft-labs/sorograft-web/issues/44) Wrap long subjects without breaking mid-identifier** (bug). Long subjects like `VaultError::InsufficientBalance` wrap at arbitrary characters (`overflow-wrap: anywhere` in `.subject code`).
- **[#46](https://github.com/sorograft-labs/sorograft-web/issues/46) Show the report's format version and engine version** (enhancement). The JSON has `format_version`; the page doesn't show it, nor the engine version from #1.
- **[#48](https://github.com/sorograft-labs/sorograft-web/issues/48) Highlight the most important finding** (enhancement). Users scan the table to find what to fix first.
- **[#50](https://github.com/sorograft-labs/sorograft-web/issues/50) Empty-state guidance** (enhancement). Before both builds are loaded, the result area is blank.

### medium

- **[#41](https://github.com/sorograft-labs/sorograft-web/issues/41) Group findings by area** (enhancement). Storage, interface, error and event findings are interleaved by severity.
- **[#43](https://github.com/sorograft-labs/sorograft-web/issues/43) Print-friendly report** (enhancement). Printing the page includes the inputs and controls.
- **[#45](https://github.com/sorograft-labs/sorograft-web/issues/45) Diff summary counts per area** (enhancement). The banner shows totals only.
- **[#47](https://github.com/sorograft-labs/sorograft-web/issues/47) Render report as a downloadable HTML file** (enhancement). Sharing a report with someone without the site needs a standalone file.
- **[#49](https://github.com/sorograft-labs/sorograft-web/issues/49) Sortable table columns** (enhancement). The table order is fixed (severity, area, subject).

### high

- **[#51](https://github.com/sorograft-labs/sorograft-web/issues/51) Check a staged upgrade path (v1 → v2 → v3)** (enhancement). Contracts are sometimes upgraded in steps. Each step can be compatible with the previous one while the path as a whole breaks something (a field added in v2 and removed in v3).

## Module 5 — DX, CI & docs

Paths: `docs/, scripts/, fixtures/, .github/` · label `module:dx`

### trivial

- **[#52](https://github.com/sorograft-labs/sorograft-web/issues/52) Add a link check for the docs** (enhancement · good first issue). Docs link to Stellar, Drips and GitHub pages that may move.
- **[#53](https://github.com/sorograft-labs/sorograft-web/issues/53) Add CODEOWNERS per module** (enhancement · good first issue). Reviews aren't routed by module.
- **[#55](https://github.com/sorograft-labs/sorograft-web/issues/55) Enable Pages and link the live site** (enhancement). `pages.yml` deploys only once Pages is enabled.
- **[#57](https://github.com/sorograft-labs/sorograft-web/issues/57) Add a devcontainer** (enhancement). Setting up Rust with the wasm target plus Node takes a while.
- **[#59](https://github.com/sorograft-labs/sorograft-web/issues/59) Document the engine calling convention for other front ends** (enhancement). The C-ABI engine could be embedded elsewhere (a VS Code extension, a Stellar Lab plugin), but the convention lives only in a Rust comment.
- **[#60](https://github.com/sorograft-labs/sorograft-web/issues/60) Add screenshots to the README** (enhancement). The README describes the page but shows nothing.

### medium

- **[#54](https://github.com/sorograft-labs/sorograft-web/issues/54) End-to-end browser test with Playwright** (enhancement). Only the engine is tested; the page itself is checked by hand.
- **[#56](https://github.com/sorograft-labs/sorograft-web/issues/56) Lighthouse budget in CI** (enhancement). Nothing guards page weight or accessibility scores.
- **[#58](https://github.com/sorograft-labs/sorograft-web/issues/58) Keep fixtures in sync with sorograft** (enhancement). `fixtures/*.wasm` are copies of sorograft's fixtures; nothing checks they match.
- **[#61](https://github.com/sorograft-labs/sorograft-web/issues/61) Preview deployments for pull requests** (enhancement). Reviewers have to build PRs locally to see UI changes.

### high

- **[#62](https://github.com/sorograft-labs/sorograft-web/issues/62) Publish the engine as an npm package** (enhancement). Other tools (Stellar Lab plugins, VS Code extensions, explorers) could run the same checks, but the engine is only built inside this repo.
