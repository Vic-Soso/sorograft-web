#!/usr/bin/env python3
"""Single source for the issue backlog: renders ISSUES.md and the GitHub issues.

    python3 -B scripts/issues.py md   > ISSUES.md
    python3 -B scripts/issues.py json > issues.json   (used to file them)

GitHub number = position in ISSUES + FIRST - 1, skipping the numbers in SKIPPED. Inside issue text, `#@N`
refers to the Nth entry and is rendered as its GitHub number.
"""
import json
import re
import sys

REPO = "https://github.com/sorograft-labs/sorograft-web"
FIRST = 1

MODULES = [
    ("engine", "Module 1 — Engine", "engine/"),
    ("rpc", "Module 2 — RPC", "web/src/rpc.ts"),
    ("ui", "Module 3 — UI", "web/index.html, web/src/main.ts, web/src/style.css"),
    ("report", "Module 4 — Report", "web/src/render.ts"),
    ("dx", "Module 5 — DX, CI & docs", "docs/, scripts/, fixtures/, .github/"),
]

GOOD_FIRST = {1, 2, 14, 15, 26, 27, 39, 40, 52, 53}
BIG = (17, 7)

# (module, effort, type, title, problem, change, done_when)
ISSUES = [
    # ---------------- engine ----------------
    ("engine", "trivial", "enhancement", "Export the engine and sorograft versions",
     "The page cannot tell which sorograft commit its engine was built from (`rev` in `engine/Cargo.toml`), so a user reporting a wrong verdict can't say which rules they ran.",
     "Add `sg_version()` returning `sorograft-engine <version> (sorograft <rev>)`. Take the rev from a build-time env var set in `scripts/build-engine.sh` with `option_env!`, falling back to `unknown`.",
     "The footer shows the version (coordinate with module:ui); a unit test covers the string."),
    ("engine", "trivial", "enhancement", "Return the markdown report too",
     "`check` in `engine/src/lib.rs` returns only JSON. sorograft already renders Markdown (`sorograft::report::markdown`), which users want to paste into PRs.",
     "Add `check_markdown` and an `sg_check_markdown` export alongside `sg_check`.",
     "Unit test on the fixtures; output starts with `### sorograft:`."),
    ("engine", "medium", "enhancement", "Shrink the engine below 250 KB",
     "`sorograft.wasm` is about 330 KB. clap is pulled in through sorograft's dependencies although the engine never parses arguments.",
     "Measure with `twiggy top` and remove the largest unused code. Options include a `cli` cargo feature in sorograft (default on) that gates clap, and `wasm-opt -Oz` in `scripts/build-engine.sh` if the binary is available. Record before/after sizes in the PR.",
     "Engine under 250 KB with identical smoke-test results. If sorograft needs a change, link the sorograft PR."),
    ("engine", "trivial", "bug", "Bound the size of inputs to `sg_check`",
     "`sg_alloc` allocates whatever length JS asks for. A huge dropped file makes the tab allocate it twice (JS buffer plus engine copy).",
     "Reject inputs over 16 MiB in `check` and `inspect` with a clear error (Soroban contract wasm is limited far below that). Check in JS before copying too (coordinate with module:ui).",
     "Unit test with an oversized slice returns the error."),
    ("engine", "medium", "enhancement", "Decode the contract instance storage for display",
     "`code_key` reads the instance entry only to find the wasm hash. The instance also holds the contract's instance storage, which would show users what's actually stored (e.g. a `Config` map).",
     "Add `instance_storage(entry) -> JSON` listing each stored key/value as rendered `ScVal`s (use stellar-xdr's serde JSON). No interpretation, just display.",
     "Unit test with a hand-built instance entry."),
    ("engine", "trivial", "enhancement", "Add rustdoc examples for each exported function",
     "The calling convention is documented at the top of `engine/src/lib.rs`, but `check`, `inspect`, `instance_key`, `code_key` and `code_wasm` have one-line docs.",
     "Add a short example to each, compiled as doc tests where possible.",
     "`cargo test --doc` passes."),
    ("engine", "high", "enhancement", "Compare a contract's live storage against the new types",
     "The page checks whether stored values *could* decode. With the instance entry already fetched, it could check whether the values actually stored *do* decode with the new build's types.",
     "Add `check_instance(entry, new_wasm)`: for each instance-storage value that is a map or vector, try to match it to a struct/union in the new interface (by shape and key names) and report mismatches as extra findings. Mark it experimental.",
     "Unit tests with matching and mismatching stored maps. Overlaps #@5."),
    ("engine", "trivial", "enhancement", "Report which spec-shaking model a build uses",
     "Users don't know whether types they expect were shaken out of the spec (see sorograft's limitations doc).",
     "Include `soroban_spec::shaking::model_for_meta`'s result in `inspect` output as `spec_shaking`.",
     "Unit test on a fixture."),
    ("engine", "medium", "enhancement", "Accept a base64 contract spec instead of a wasm",
     "Explorers and `stellar contract info interface --output xdr-base64` give a spec without the wasm.",
     "Add `check_specs(old_b64, new_b64)` using `soroban_spec::read::parse_base64` and `sorograft::spec::from_entries`.",
     "Unit test using the base64 spec of a fixture."),
    ("engine", "trivial", "enhancement", "Bump sorograft automatically",
     "`engine/Cargo.toml` pins sorograft by commit; nothing tells us when sorograft main moves.",
     "Add a weekly workflow that compares the pinned rev with sorograft's main and opens an issue (not a PR) when they differ, listing the commits.",
     "Workflow present and actionlint-clean."),
    ("engine", "medium", "enhancement", "Run the engine in a Web Worker",
     "Checks run on the main thread. A large contract freezes the page for a moment.",
     "Load the engine inside a module Worker and talk to it with `postMessage`; keep the `Engine` class API but make it async.",
     "Page stays responsive; the smoke test still passes."),
    ("engine", "trivial", "bug", "Make error messages say which input failed",
     "`inspect` errors don't say which build failed, so the page can only show a generic message.",
     "Prefix inspect errors with the side, mirroring `check` (`deployed build:` / `new build:`); add a `side` parameter or wrap in JS (coordinate with module:ui).",
     "Unit test; the page shows the side."),
    ("engine", "medium", "enhancement", "Native benchmark for engine size and speed",
     "There is no record of engine size or check time, so regressions go unnoticed.",
     "Add a CI step printing the wasm size and a Node timing of 100 checks on the fixtures to the job summary; fail if size grows over 10% against a committed baseline file.",
     "Job summary shows both numbers."),
    # ---------------- rpc ----------------
    ("rpc", "trivial", "enhancement", "Add a timeout to RPC calls",
     "`getLedgerEntry` in `web/src/rpc.ts` waits forever on a slow server.",
     "Use `AbortSignal.timeout(15000)` and turn the abort into `the RPC did not answer within 15 s`.",
     "Manual test with a non-responding URL described in the PR."),
    ("rpc", "trivial", "enhancement", "Validate the custom RPC URL before fetching",
     "A typo in the custom RPC field (`web/index.html`, `#old-rpc`) produces a generic fetch error.",
     "Check it parses with `new URL()` and uses `https:` (allow `http://localhost`) before calling the RPC; show a specific message otherwise.",
     "Unit-level check in a small helper; manual test noted in PR."),
    ("rpc", "medium", "enhancement", "Fetch the code by wasm hash",
     "Upgrade proposals reference the new code by its hash (installed before the upgrade call). The page can only fetch by contract ID.",
     "Accept a 64-hex-character hash in the ID field and build the `ContractCode` key directly (new engine export `code_key_from_hash`; coordinate with module:engine).",
     "Fetching a known testnet wasm hash works; documented in docs/configuration.md."),
    ("rpc", "high", "enhancement", "Restore-aware fetching: explain archived entries",
     "When the instance or code entry is archived, `getLedgerEntries` returns nothing and the page says \"not found\". Users can't tell archived from wrong network.",
     "Call `getNetwork` first to confirm the passphrase matches the selected network, and use the `liveUntilLedgerSeq` in responses to explain expiry. For a missing entry, say whether it's likely archived (contract exists but code missing) and link to restore docs.",
     "Messages covered by unit tests with recorded responses."),
    ("rpc", "trivial", "enhancement", "Remember the last custom RPC URL",
     "The custom URL has to be retyped on every visit.",
     "Store it in `localStorage` (wrapped in try/catch, the page must work without it) and prefill both sides.",
     "Manual test noted in PR; page works in a private window."),
    ("rpc", "medium", "enhancement", "Add futurenet and a provider picker for mainnet",
     "`NETWORKS` in `rpc.ts` has testnet only. Mainnet users must know a provider URL.",
     "Add futurenet (SDF's public endpoint, verify the URL) and a short list of mainnet providers from the Stellar docs providers page that allow CORS, labelled with the provider name. Verify CORS for each in the PR.",
     "Dropdown shows them; docs/configuration.md updated with the verification date."),
    ("rpc", "trivial", "enhancement", "Show the wasm hash after fetching",
     "After a fetch the status shows only the shortened contract ID; the wasm hash, which identifies the build, is hidden.",
     "Return the hash from `fetchContractWasm` (engine can expose it from `code_key`) and show it in the status line.",
     "Status shows `wasm 1a2b…` after fetching."),
    ("rpc", "medium", "enhancement", "Fetch both sides from one contract's history",
     "A common question is \"is the upgrade this contract just did safe?\". The old wasm hash is in the contract's history, not its current state.",
     "Investigate whether RPC `getTransactions`/`getEvents` can find the previous wasm hash of a contract after an `update_current_contract_wasm`; document findings, and implement if feasible.",
     "A written finding in the PR; if implemented, a recorded-response test."),
    ("rpc", "trivial", "bug", "Trim and normalise contract IDs",
     "Pasting an ID with a trailing newline or in lowercase gives `is not a contract ID`.",
     "Trim whitespace and upper-case the ID in `main.ts` before calling `fetchContractWasm` (the engine trims, but not case).",
     "Manual test noted; small unit test of the helper."),
    ("rpc", "medium", "enhancement", "Retry once on transient RPC errors",
     "A 429 or 503 from the RPC fails the fetch immediately.",
     "Retry once after 1 s on 429/502/503/504, honouring `Retry-After` up to 5 s.",
     "Unit test with a stubbed `fetch`."),
    ("rpc", "trivial", "enhancement", "Show which RPC answered",
     "With a custom URL users can't confirm which server they actually queried.",
     "Add the RPC host to the status line after a successful fetch.",
     "Manual test noted in PR."),
    ("rpc", "medium", "enhancement", "Test rpc.ts with recorded responses",
     "`rpc.ts` has no tests; its error mapping is only checked by hand.",
     "Add Node's built-in test runner (`node --test`) with a stubbed `fetch` and recorded testnet responses committed as JSON under `fixtures/rpc/`. No new dependency.",
     "`npm test` runs them in CI."),
    # ---------------- ui ----------------
    ("ui", "trivial", "enhancement", "Add a light/dark theme toggle",
     "`style.css` follows the system theme and already supports `[data-theme]`, but there's no control to switch.",
     "Add a toggle in the header that sets `data-theme` on `<html>` and remembers it in `localStorage` (try/catch).",
     "Screenshots in both themes in the PR."),
    ("ui", "trivial", "enhancement", "Swap the deployed and new builds",
     "If a user loads the builds the wrong way round, they have to reload both.",
     "Add a swap button between the panels that exchanges `builds.old` and `builds.new` and re-runs.",
     "Manual test noted; works at phone width."),
    ("ui", "trivial", "enhancement", "Clear a loaded build",
     "There's no way to unload a build once set.",
     "Add a small clear button in each panel's status line that resets the side and the result.",
     "Manual test noted."),
    ("ui", "medium", "enhancement", "Shareable links for fetched contracts",
     "A report for two contract IDs can't be shared; the other person has to retype both.",
     "Put `old=C...&new=C...&net=testnet` in the URL hash after a fetch, and fetch automatically when the page opens with them. Never put file contents or custom RPC URLs with credentials in the URL.",
     "Opening a shared link reproduces the report; documented in docs/configuration.md."),
    ("ui", "trivial", "enhancement", "Keyboard and screen-reader pass",
     "The drop zones are labels wrapping hidden inputs; focus styling exists but hasn't been checked with a screen reader.",
     "Check with VoiceOver or NVDA: drop zones announce their purpose, status lines are `aria-live`, the verdict is announced. Fix what's missing.",
     "PR lists what was tested and fixed."),
    ("ui", "medium", "enhancement", "Show each build's interface side by side",
     "The page shows findings but not what each build contains. `engine.inspect` already returns it.",
     "Add a collapsible \"Interfaces\" section listing functions, types, errors and events of both builds, highlighting names that differ.",
     "Screenshot in PR; uses textContent only."),
    ("ui", "trivial", "enhancement", "Show a loading state while the engine loads",
     "On a slow connection nothing indicates the engine is still loading; example buttons appear to do nothing.",
     "Disable the example buttons and fetch forms until `enginePromise` resolves, with a short `Loading engine…` note.",
     "Throttled-network screenshot in PR."),
    ("ui", "trivial", "bug", "Reject non-wasm files early",
     "Dropping a PNG shows the engine's parser error.",
     "Check the first four bytes for `\\0asm` in `setBuild` and show `not a wasm file` in the panel status.",
     "Manual test noted."),
    ("ui", "medium", "enhancement", "Make it installable as a PWA that works offline",
     "The page is static and needs no server, so it could work offline, but it doesn't register a service worker.",
     "Add a manifest and a small service worker that caches the shell and `sorograft.wasm`. No dependency (no workbox).",
     "Works offline after first visit; Lighthouse PWA checks pass."),
    ("ui", "trivial", "enhancement", "Add favicon and social preview",
     "The page has no favicon or Open Graph tags, so shared links look bare.",
     "Add an SVG favicon and `og:title`/`og:description`/`og:image` (a simple generated image committed as SVG, not a binary outside fixtures/).",
     "Link preview checked with a validator; screenshot in PR."),
    ("ui", "medium", "enhancement", "Paste a wasm as base64",
     "Some tools give the wasm as base64 text, not a file.",
     "Add a \"paste base64\" option to each panel that decodes with `atob` and loads it.",
     "Manual test with a fixture's base64."),
    ("ui", "trivial", "enhancement", "Explain the verdict levels in the page",
     "The page shows \"breaking\", \"warning\", \"info\" without explaining them.",
     "Add a short legend under the controls, matching sorograft's docs/rules.md definitions.",
     "Screenshot in PR."),
    ("ui", "high", "enhancement", "Batch mode: check many contract pairs at once",
     "Teams upgrading several contracts (a protocol with a pool, a factory and a token) check them one pair at a time.",
     "Add a batch view: paste lines of `old_id new_id` (or drop several file pairs), fetch each, and show one summary row per pair with its verdict, expanding to the full report. Reuse `fetchContractWasm` and `renderReport`.",
     "Works for three testnet pairs; one failing fetch doesn't stop the others. Screenshot in PR."),
    # ---------------- report ----------------
    ("report", "trivial", "enhancement", "Filter findings by severity",
     "`renderReport` in `web/src/render.ts` has one toggle (show additions). Long reports need per-severity filters.",
     "Add chips for breaking / warning / info that toggle rows, replacing the checkbox.",
     "Screenshot in PR; default shows breaking and warning."),
    ("report", "trivial", "enhancement", "Copy the report as Markdown",
     "Users paste results into PRs; today they can only download JSON.",
     "Add a \"Copy as Markdown\" button. Render from the JSON in TS, or use the engine export from #@2 once available.",
     "Clipboard contains a table; manual test noted."),
    ("report", "medium", "enhancement", "Group findings by area",
     "Storage, interface, error and event findings are interleaved by severity.",
     "Add a \"group by area\" view with a heading per area, keeping severity order inside.",
     "Screenshot in PR."),
    ("report", "trivial", "enhancement", "Expand a finding to show the rule explanation",
     "Each rule links to GitHub; reading it means leaving the page.",
     "Embed short rule explanations (copied from sorograft's docs/rules.md into a JSON file built at build time) and show them when a row is expanded.",
     "Row expands with the explanation; screenshot in PR."),
    ("report", "medium", "enhancement", "Print-friendly report",
     "Printing the page includes the inputs and controls.",
     "Add `@media print` styles that hide inputs and show the verdict, builds and full table.",
     "PDF printout attached to PR."),
    ("report", "trivial", "bug", "Wrap long subjects without breaking mid-identifier",
     "Long subjects like `VaultError::InsufficientBalance` wrap at arbitrary characters (`overflow-wrap: anywhere` in `.subject code`).",
     "Insert `<wbr>` after `::` and `.` when rendering subjects (as text nodes, not innerHTML) and use `overflow-wrap: break-word`.",
     "Screenshot at phone width in PR."),
    ("report", "medium", "enhancement", "Diff summary counts per area",
     "The banner shows totals only.",
     "Add a compact per-area breakdown (storage 2 breaking, interface 2 breaking …) under the banner.",
     "Screenshot in PR."),
    ("report", "trivial", "enhancement", "Show the report's format version and engine version",
     "The JSON has `format_version`; the page doesn't show it, nor the engine version from #@1.",
     "Add a small muted line under the table.",
     "Screenshot in PR."),
    ("report", "medium", "enhancement", "Render report as a downloadable HTML file",
     "Sharing a report with someone without the site needs a standalone file.",
     "Add \"Download HTML\" producing a self-contained file with the banner and table (inline CSS, no scripts).",
     "Downloaded file opens offline; contains every finding."),
    ("report", "trivial", "enhancement", "Highlight the most important finding",
     "Users scan the table to find what to fix first.",
     "Above the table, show the first breaking finding with its \"What to do\" text (from #@42's data).",
     "Screenshot in PR. Depends on #@42."),
    ("report", "medium", "enhancement", "Sortable table columns",
     "The table order is fixed (severity, area, subject).",
     "Make headers clickable to sort by rule, area or subject, keeping keyboard access.",
     "Manual test noted; screenshot in PR."),
    ("report", "trivial", "enhancement", "Empty-state guidance",
     "Before both builds are loaded, the result area is blank.",
     "Show a short explanation of what will appear and a pointer to the example buttons.",
     "Screenshot in PR."),
    ("report", "high", "enhancement", "Check a staged upgrade path (v1 → v2 → v3)",
     "Contracts are sometimes upgraded in steps. Each step can be compatible with the previous one while the path as a whole breaks something (a field added in v2 and removed in v3).",
     "Allow a third build and show the reports for v1→v2, v2→v3 and v1→v3 side by side, highlighting findings that only appear end to end.",
     "Works on three builds made from the example vault (add a v3 fixture in sorograft first). Screenshot in PR."),
    # ---------------- dx ----------------
    ("dx", "trivial", "enhancement", "Add a link check for the docs",
     "Docs link to Stellar, Drips and GitHub pages that may move.",
     "Add `.github/workflows/links.yml` with lychee (pinned by SHA) on `*.md` and `docs/**`, weekly and on Markdown PRs.",
     "Workflow green."),
    ("dx", "trivial", "enhancement", "Add CODEOWNERS per module",
     "Reviews aren't routed by module.",
     "Add `.github/CODEOWNERS` mapping module paths to maintainers.",
     "File present."),
    ("dx", "medium", "enhancement", "End-to-end browser test with Playwright",
     "Only the engine is tested; the page itself is checked by hand.",
     "Add a Playwright test (dev dependency) that opens `#example=breaking` on `vite preview` and asserts the verdict banner and row count. Run it in CI.",
     "Job green in CI; install with `--ignore-scripts` plus explicit browser install."),
    ("dx", "trivial", "enhancement", "Enable Pages and link the live site",
     "`pages.yml` deploys only once Pages is enabled.",
     "After a maintainer enables Pages, add the live URL to the README and the repository About box.",
     "Site live; README links it."),
    ("dx", "medium", "enhancement", "Lighthouse budget in CI",
     "Nothing guards page weight or accessibility scores.",
     "Run Lighthouse CI on the built site and fail below 90 for performance and accessibility.",
     "Job green; scores in the job summary."),
    ("dx", "trivial", "enhancement", "Add a devcontainer",
     "Setting up Rust with the wasm target plus Node takes a while.",
     "Add `.devcontainer/devcontainer.json` with the Rust and Node features and the wasm target. No post-create script beyond `npm ci --ignore-scripts`.",
     "Codespace opens and `npm run engine && npm run build` works."),
    ("dx", "medium", "enhancement", "Keep fixtures in sync with sorograft",
     "`fixtures/*.wasm` are copies of sorograft's fixtures; nothing checks they match.",
     "Add a CI job that downloads sorograft's fixtures at the pinned rev and compares hashes.",
     "Job fails when they diverge."),
    ("dx", "trivial", "enhancement", "Document the engine calling convention for other front ends",
     "The C-ABI engine could be embedded elsewhere (a VS Code extension, a Stellar Lab plugin), but the convention lives only in a Rust comment.",
     "Add `docs/embedding.md` with a minimal JS example taken from `scripts/smoke.mjs`.",
     "Page in docs; example runs with Node."),
    ("dx", "trivial", "enhancement", "Add screenshots to the README",
     "The README describes the page but shows nothing.",
     "Add light and dark screenshots of `#example=breaking` (SVG or linked image, no binaries outside fixtures/; host in an issue attachment if needed).",
     "README shows them."),
    ("dx", "medium", "enhancement", "Preview deployments for pull requests",
     "Reviewers have to build PRs locally to see UI changes.",
     "Build the site on PRs and upload it as an artifact with a short how-to-view note in the job summary. Avoid `pull_request_target`.",
     "Artifact available on PR runs."),
    ("dx", "high", "enhancement", "Publish the engine as an npm package",
     "Other tools (Stellar Lab plugins, VS Code extensions, explorers) could run the same checks, but the engine is only built inside this repo.",
     "Publish `engine.wasm` plus a small typed loader (the `Engine` class from `web/src/engine.ts`) as an npm package from a release workflow with provenance (`npm publish --provenance`). No install scripts.",
     "Package installs and runs the smoke test from a clean project; release workflow documented. Maintainers set up the npm token."),
]
# GitHub numbers taken by pull requests while the backlog was being filed.
SKIPPED = [62]


def num(i):  # 1-based index -> GitHub number
    n = FIRST + i - 1
    for s in SKIPPED:
        if n >= s:
            n += 1
    return n

def expand(text):
    return re.sub(r"#@(\d+)", lambda m: f"#{num(int(m.group(1)))}", text)

def body(i, issue):
    mod, effort, typ, title, problem, change, done = issue
    return (f"## Problem\n\n{expand(problem)}\n\n## What to do\n\n{expand(change)}\n\n"
            f"## Acceptance criteria\n\n- [ ] {expand(done)}\n- [ ] `npm run build` passes (and `cargo fmt`/`clippy`/`test` in `engine/` for engine changes)\n"
            f"- [ ] Docs and `CHANGELOG.md` updated if behaviour changed\n\n"
            f"Module: `module:{mod}` · Effort: `{effort}`. Comment to claim this issue and wait to be assigned; see [CONTRIBUTING.md]({REPO}/blob/main/CONTRIBUTING.md).\n")

def labels(i, issue):
    mod, effort, typ = issue[:3]
    out = [typ, f"module:{mod}", effort, "Stellar Wave"]
    if i in GOOD_FIRST:
        out.append("good first issue")
    return out

def md():
    o = ["# Issues", "",
         f"{len(ISSUES)} scoped issues, grouped by module and tagged **trivial** / **medium** / **high** by implementation effort, not importance.", "",
         "Every issue says what is true today (naming real files and functions in this repository), what to change, and how a reviewer knows it is done.", "",
         f"**All of them are filed as [GitHub issues]({REPO}/issues) with the same numbers.** This file is the readable index; claiming, assignment and discussion happen on GitHub. Read [CONTRIBUTING.md](CONTRIBUTING.md) first.", "",
         "## Where to start", "",
         "New here? These are small and have an obvious finished state: " + ", ".join(f"[#{num(i)}]({REPO}/issues/{num(i)})" for i in sorted(GOOD_FIRST)) + ".", "",
         f"Biggest impact: **#{num(BIG[0])}** and **#{num(BIG[1])}**.", "",
         "| Module | Issues | trivial | medium | high |", "|---|---|---|---|---|"]
    for key, name, paths in MODULES:
        idx = [i for i, x in enumerate(ISSUES, 1) if x[0] == key]
        c = lambda e: sum(1 for i in idx if ISSUES[i-1][1] == e)
        o.append(f"| {name} (`{paths}`) | {num(idx[0])}–{num(idx[-1])} | {c('trivial')} | {c('medium')} | {c('high')} |")
    for key, name, paths in MODULES:
        o += ["", f"## {name}", "", f"Paths: `{paths}` · label `module:{key}`"]
        for effort in ("trivial", "medium", "high"):
            items = [(i, x) for i, x in enumerate(ISSUES, 1) if x[0] == key and x[1] == effort]
            if not items:
                continue
            o += ["", f"### {effort}", ""]
            for i, x in items:
                gfi = " · good first issue" if i in GOOD_FIRST else ""
                o.append(f"- **[#{num(i)}]({REPO}/issues/{num(i)}) {x[3]}** ({x[2]}{gfi}). {expand(x[4])}")
    return "\n".join(o) + "\n"

if __name__ == "__main__":
    if sys.argv[1:] == ["md"]:
        sys.stdout.write(md())
    elif sys.argv[1:] == ["json"]:
        json.dump([{"number": num(i), "title": x[3], "body": body(i, x), "labels": labels(i, x)}
                   for i, x in enumerate(ISSUES, 1)], sys.stdout, indent=1)
    else:
        sys.exit(__doc__)
