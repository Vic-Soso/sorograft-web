# Module: dx

**Paths:** `docs/`, `scripts/`, `fixtures/`, `.github/`. **Label:** `module:dx`

- `fixtures/*.wasm`: the example vault contracts from sorograft (`examples/vault-*` there). They're the only binaries the malware guard accepts.
- `scripts/build-engine.sh`: builds the engine and copies it and the fixtures into `web/public/`.
- `scripts/smoke.mjs`: loads the built engine in Node and checks the verdicts on the fixtures (runs in CI).
- `.github/workflows/ci.yml`: engine fmt/clippy/test, web type-check/build/smoke, spelling. `pages.yml` deploys to GitHub Pages. `security.yml` runs cargo audit and npm audit. `malware-guard.yml` runs on every PR.

## Keeping sorograft current

`engine/Cargo.toml` pins sorograft by commit, so the engine changes only when someone bumps it on purpose. Every Monday the **sorograft drift** workflow (`.github/workflows/sorograft-drift.yml`) compares that rev with sorograft's `main`. If `main` has moved, it opens an issue titled "sorograft main has moved past the pinned rev" listing the new commits, or updates the one already open. It never opens a pull request: a bump can change the JSON report the UI reads, so a person should do it and check sorograft's CHANGELOG. Run it by hand from the Actions tab (`workflow_dispatch`), or locally with `GH_TOKEN=… bash .github/scripts/sorograft-drift.sh`.
