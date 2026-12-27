# Module: dx

**Paths:** `docs/`, `scripts/`, `fixtures/`, `.github/`. **Label:** `module:dx`

- `fixtures/*.wasm`: the example vault contracts from sorograft (`examples/vault-*` there). They're the only binaries the malware guard accepts.
- `scripts/build-engine.sh`: builds the engine and copies it and the fixtures into `web/public/`.
- `scripts/smoke.mjs`: loads the built engine in Node and checks the verdicts on the fixtures (runs in CI).
- `.github/workflows/ci.yml`: engine fmt/clippy/test, web type-check/build/smoke, spelling. `pages.yml` deploys to GitHub Pages. `security.yml` runs cargo audit and npm audit. `malware-guard.yml` runs on every PR.
