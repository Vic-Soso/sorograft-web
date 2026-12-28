# Changelog

All notable changes to this project are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Added

- Compare two Soroban contract builds in the browser: drop files, or fetch the deployed build by contract ID over Stellar RPC (testnet, or a custom RPC URL).
- The sorograft engine compiled to WebAssembly with a plain C ABI: no wasm-bindgen, no Stellar JS SDK.
- Verdict banner, findings table linked to sorograft's rule docs, JSON download, light and dark themes.
- Example vault contracts and `#example=safe|breaking` deep links.
- Fetch a build by its wasm hash, for code installed by an upgrade proposal but not used by any contract yet (#16).
- A fetched build's status shows its wasm hash; hover for the full hash (#20).
- The status names the RPC host while fetching and after a fetch (#24).
- The last custom RPC URL that worked is remembered in this browser and prefilled on both sides (#18).
- The report notes when a build's spec may be shaken (soroban-sdk 30 and later), so types no function uses can't be checked (#8).
- Engine: `check_specs` / `engine.checkSpecs` compare two base64 contract specs without the wasm (#9).
- docs/embedding.md: the engine's C ABI and a minimal JavaScript host, for embedding it elsewhere (#59).
- A weekly workflow opens an issue when sorograft's main moves past the commit the engine pins (#10).
- A Clear button beside each panel's status unloads that build (#28).
- A legend explains breaking, warning and info and how they make the verdict; the verdict banner links to it (#37).
- SVG favicon, theme colour and Open Graph tags with a preview image (#35).
- Paste a build as base64 text, standard or URL-safe, wrapped or not (#36).
- A collapsible Interfaces section lists both builds' functions, types, errors and events side by side, tagging names that were added or removed (#31).
- Each finding expands to show its rule's explanation from sorograft's docs, compiled into the engine (#42).
- A "Fix first" callout above the findings names the first breaking finding with its rule's advice (#48).
- A per-area breakdown of breaking findings and warnings under the verdict (#45).
- Sort the findings by severity, rule, area or subject, with keyboard access (#49).
- Print-friendly report: printing shows the verdict, builds, findings and interfaces only (#43).

### Changed

- Files that are not wasm, or are larger than any contract can be, are rejected in the panel instead of reaching the engine; the engine caps inputs at 16 MiB too.
- Errors say which build failed.
- Pasted contract IDs are trimmed and upper-cased.
- Buttons that need the engine are disabled until it loads, with a loading note.
- The result area explains what will appear before both builds are loaded.
- Long subjects wrap between identifiers (after `::`, `.` and `(`).
- A rate-limited or overloaded RPC (429, 502, 503, 504) is retried once, honouring Retry-After up to 5 s (#23).
- The engine uses sorograft main (2f6570c): SG009 (reordered arguments), SG204 (renamed error enum), clearer messages and a stable sort order.
