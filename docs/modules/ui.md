# Module: ui

**Code:** `web/index.html`, `web/src/main.ts`, `web/src/style.css`. **Label:** `module:ui`

`main.ts` holds the two inputs (`builds.old`, `builds.new`). Each can be set by file picker, drag and drop, contract-ID fetch, or the example buttons. `clearBuild(side)` unloads one side again (the Clear button beside its status), resetting its inputs and the result, and moves focus to that side's file picker. When both are set, `run()` calls the engine and hands the report to the report module. The page has no framework and no runtime dependencies.

Colours are CSS custom properties on `:root`, with a dark theme under `prefers-color-scheme` and `[data-theme]`. The layout must work down to phone width without horizontal page scroll; only the findings table scrolls, inside its own frame.

The severity legend (`#legend`, under the controls) uses the definitions from sorograft's [rules.md](https://github.com/sorograft-labs/sorograft/blob/main/docs/rules.md); keep the two in step. The verdict banner's "What does this mean?" button opens it.
