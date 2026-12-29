# Module: report

**Code:** `web/src/render.ts`. **Label:** `module:report`

`renderReport` draws the verdict banner, the soroban-sdk versions of both builds, and the findings table, with rule ids linking to sorograft's `docs/rules.md`. `renderError` shows a failure. All text from reports and files is set with `textContent`, never `innerHTML`: subjects and messages come from untrusted contract specs.

Below the findings, `renderInterfaces` adds a collapsed **Interfaces** section: the function, struct, enum, error-enum and event names of each build (from `engine.inspect`), side by side, one column on narrow screens. A name only in the deployed build is tagged *removed* and one only in the new build *added*. It lists names, not signatures; the findings table says what changed inside a name.

## Rule explanations

Each finding has a **Why?** button that expands a row with the rule's documentation. The text comes from the engine (`engine.explain`), which compiles in sorograft's `docs/rules.md` from the pinned sorograft commit. So it always matches the checks that ran and never needs fetching. `markdownLite` renders the small Markdown subset rules.md uses as DOM text nodes; it never parses HTML, so rules.md can't inject markup.

## Fix first

When the verdict is breaking, a callout above the table names the first breaking finding. The report is sorted worst first, storage before interface, so it is usually the change that would corrupt stored data. It quotes the **What to do** paragraph of that rule from rules.md (`whatToDo`). Rules without one get a link to their section instead.

## Per-area breakdown

Under the verdict, `areaBreakdown` sums breaking findings and warnings per area, in report order (storage, interface, errors, events). Areas with only info findings, or none, are left out, so a compatible report shows no line at all.

## Sorting

The Severity, Rule, Area and Subject headers are buttons, so they work with a keyboard: activate one to sort by that column, again to reverse. `aria-sort` marks the active column for screen readers. Area sorts in report order (storage, interface, errors, events), not alphabetically. Severity restores the report's own order, and ties always keep it. Sorting closes any open explanation rows.

## Printing

`@media print` in `style.css` prints the report alone: inputs, examples, controls, legend, footer and the Why?/legend buttons are hidden, colours go black on white, and rows don't split across pages. `main.ts` opens the collapsed Interfaces section before printing and closes it again after, so the printout lists both interfaces. Use the browser's Print (or Save as PDF) to share a report with someone who won't open the page.
