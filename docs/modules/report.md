# Module: report

**Code:** `web/src/render.ts`. **Label:** `module:report`

`renderReport` draws the verdict banner, the soroban-sdk versions of both builds, and the findings table, with rule ids linking to sorograft's `docs/rules.md`. `renderError` shows a failure. All text from reports and files is set with `textContent`, never `innerHTML`: subjects and messages come from untrusted contract specs.
