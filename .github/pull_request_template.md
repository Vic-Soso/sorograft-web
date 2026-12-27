## Summary

<!-- What does this PR do, and why? -->

Closes #<!-- issue number -->

## Module

<!-- engine / rpc / ui / report / dx. See CONTRIBUTING.md. -->

## Checklist

- [ ] I was assigned the issue above before starting
- [ ] `npm run build` passes (type-check and build); engine changes: `cargo fmt`, `cargo clippy -- -D warnings` and `cargo test` in `engine/`
- [ ] Tested in a browser; screenshots attached for visual changes (light and dark, phone width)
- [ ] `docs/` updated if behaviour changed
- [ ] `CHANGELOG.md` has an entry under `[Unreleased]` for user-facing changes
- [ ] No new runtime dependencies; any new dev dependency is explained
- [ ] Untrusted text is rendered with `textContent`, never `innerHTML`
