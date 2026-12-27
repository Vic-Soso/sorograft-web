# Security policy

## Reporting a vulnerability

Report privately through [GitHub private vulnerability reporting](https://github.com/sorograft-labs/sorograft-web/security/advisories/new), not in a public issue.

The page handles untrusted input: wasm files, contract specs inside them, and RPC responses. Script injection through any of them, a way to make the page send data anywhere other than the RPC the user chose, or a crash or hang of the tab from a crafted file is a vulnerability.

## Supply chain

Open-source Stellar repositories have been targeted by malicious pull requests that hide code in editor tasks, install hooks or build scripts. This repository defends against that:

- **Every PR runs the malware guard** (`.github/workflows/malware-guard.yml`; it reads files and executes nothing). It fails a PR that adds editor auto-run tasks, npm install hooks, a `build.rs`, `.cargo/config.toml`, disguised scripts, symlinks out of the repository, binaries outside `fixtures/`, or code hidden behind long runs of whitespace.
- **npm never runs install scripts here.** CI and the docs use `npm ci --ignore-scripts`. The page has no runtime npm dependencies; Vite and TypeScript are the only dev dependencies.
- **Rust dependencies come from crates.io**, plus the sorograft library from this organisation, pinned to a commit.
- `cargo audit` and `npm audit` run weekly and on every dependency change (`.github/workflows/security.yml`).
- **Protect yourself:** keep `"task.allowAutomaticTasks": "off"` in your editor, and read install scripts before running `npm install` on code you did not write.
