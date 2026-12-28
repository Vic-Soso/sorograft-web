// Renders a sorograft report into the page. All text from reports and files
// goes through textContent, never innerHTML.

import type { Finding, Interface, Report } from "./engine";

const RULES = "https://github.com/sorograft-labs/sorograft/blob/main/docs/rules.md";

const HEADLINES: Record<Report["verdict"], string> = {
  compatible: "Compatible: safe to upgrade",
  "needs-attention": "Needs attention: safe on chain, but clients or bindings are affected",
  breaking: "Breaking: this upgrade breaks something that works today",
};

function el<K extends keyof HTMLElementTagNameMap>(tag: K, cls?: string, text?: string): HTMLElementTagNameMap[K] {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text !== undefined) e.textContent = text;
  return e;
}

function plural(n: number, word: string): string {
  return `${n} ${word}${n === 1 ? "" : "s"}`;
}

export function renderReport(target: HTMLElement, report: Report, builds: { old: Interface; new: Interface }, showInfo: boolean): void {
  target.replaceChildren();

  const banner = el("div", `verdict verdict-${report.verdict}`);
  banner.append(el("strong", undefined, HEADLINES[report.verdict]));
  banner.append(
    el("span", "counts", `${report.breaking} breaking · ${plural(report.warnings, "warning")} · ${report.info} info`),
  );
  // Opens the severity legend that sits just above the result.
  const explain = el("button", "explain", "What does this mean?");
  explain.type = "button";
  explain.addEventListener("click", () => {
    const legend = document.querySelector<HTMLDetailsElement>("#legend");
    if (!legend) return;
    legend.open = true;
    legend.scrollIntoView({ block: "nearest", behavior: "smooth" });
  });
  banner.append(explain);
  target.append(banner);

  const sdk = (i: Interface) => (i.sdk_version ?? "not recorded").split("#")[0];
  target.append(el("p", "builds", `Deployed build: soroban-sdk ${sdk(builds.old)} · New build: soroban-sdk ${sdk(builds.new)}`));
  // A shaken spec leaves out types no function uses (a storage-only
  // DataKey, for example), so sorograft can't check them.
  const shaken = (["old", "new"] as const).filter((s) => builds[s].spec_shaking !== "none");
  if (shaken.length) {
    const which = shaken.length === 2 ? "Both builds" : shaken[0] === "old" ? "The deployed build" : "The new build";
    const note = el("p", "builds shaking");
    note.append(`${which} may leave types no function uses out of the spec, so changes to those types can't be checked. `);
    const a = el("a", undefined, "Why?");
    a.setAttribute("href", "https://github.com/sorograft-labs/sorograft/blob/main/docs/limitations.md");
    a.setAttribute("target", "_blank");
    a.setAttribute("rel", "noopener");
    note.append(a);
    target.append(note);
  }

  const shown = report.findings.filter((f) => showInfo || f.severity !== "info");
  if (shown.length === 0) {
    target.append(el("p", "empty", report.findings.length ? "Only additions (info). Turn on “Show additions” to see them." : "No interface, storage or event changes."));
    target.append(renderInterfaces(builds));
    return;
  }

  const table = el("table", "findings");
  const head = el("tr");
  for (const h of ["Severity", "Rule", "Area", "Subject", "What it means"]) head.append(el("th", undefined, h));
  table.append(el("thead"));
  table.tHead!.append(head);
  const body = el("tbody");
  for (const f of shown) body.append(row(f));
  table.append(body);
  const wrap = el("div", "table-wrap");
  wrap.append(table);
  target.append(wrap);
  target.append(renderInterfaces(builds));
}

function row(f: Finding): HTMLTableRowElement {
  const tr = el("tr", `sev-${f.severity}`);
  tr.append(el("td", "sev", f.severity));
  const rule = el("td", "rule");
  const a = el("a", undefined, f.rule);
  a.href = `${RULES}#${f.rule.toLowerCase()}`;
  a.target = "_blank";
  a.rel = "noopener";
  rule.append(a);
  tr.append(rule);
  tr.append(el("td", "area", f.area));
  const subject = el("td", "subject");
  subject.append(breakable(f.subject));
  tr.append(subject);
  tr.append(el("td", "msg", f.message));
  return tr;
}

/** A <code> for a subject like `VaultError::InsufficientBalance`, with
 * line-break opportunities after `::`, `.` and `(` so long names wrap
 * between identifiers rather than inside them. Text nodes only. */
function breakable(subject: string): HTMLElement {
  const code = el("code");
  for (const part of subject.split(/(?<=::|\.|\()/)) {
    code.append(document.createTextNode(part), el("wbr"));
  }
  return code;
}

/** What the result area says before both builds are loaded. */
export function renderEmptyState(target: HTMLElement): void {
  const box = el("div", "empty-state");
  box.append(
    el("p", undefined, "Load the deployed build and the new build above. The verdict and every finding will appear here."),
    el("p", undefined, "Or use the example vault buttons to see a report straight away."),
  );
  target.replaceChildren(box);
}

export function renderError(target: HTMLElement, message: string): void {
  target.replaceChildren(el("div", "verdict verdict-error", message));
}

const SECTIONS = [
  ["functions", "Functions"],
  ["structs", "Structs"],
  ["unions", "Enums with data"],
  ["enums", "Enums"],
  ["errors", "Errors"],
  ["events", "Events"],
] as const;

/**
 * A collapsible "Interfaces" section: every function, type, error and
 * event name in each build, side by side. Names only in one build are
 * marked removed (deployed side) or added (new side).
 */
export function renderInterfaces(builds: { old: Interface; new: Interface }): HTMLDetailsElement {
  const details = el("details", "interfaces");
  details.append(el("summary", undefined, "Interfaces"));
  const grid = el("div", "iface-grid");
  for (const side of ["old", "new"] as const) {
    const other = side === "old" ? builds.new : builds.old;
    const col = el("div", "iface-col");
    col.append(el("h3", undefined, side === "old" ? "Deployed build" : "New build"));
    for (const [key, title] of SECTIONS) {
      const names = Object.keys(builds[side][key]).sort();
      if (names.length === 0) continue;
      col.append(el("h4", undefined, `${title} (${names.length})`));
      const ul = el("ul");
      for (const name of names) {
        const li = el("li");
        li.append(el("code", undefined, name));
        if (!(name in other[key])) {
          li.className = side === "old" ? "only-old" : "only-new";
          li.append(el("span", "tag", side === "old" ? "removed" : "added"));
        }
        ul.append(li);
      }
      col.append(ul);
    }
    grid.append(col);
  }
  details.append(grid);
  return details;
}
