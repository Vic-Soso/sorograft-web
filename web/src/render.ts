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
  target.append(banner);

  const sdk = (i: Interface) => (i.sdk_version ?? "not recorded").split("#")[0];
  target.append(el("p", "builds", `Deployed build: soroban-sdk ${sdk(builds.old)} · New build: soroban-sdk ${sdk(builds.new)}`));

  const shown = report.findings.filter((f) => showInfo || f.severity !== "info");
  if (shown.length === 0) {
    target.append(el("p", "empty", report.findings.length ? "Only additions (info). Turn on “Show additions” to see them." : "No interface, storage or event changes."));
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
  subject.append(el("code", undefined, f.subject));
  tr.append(subject);
  tr.append(el("td", "msg", f.message));
  return tr;
}

export function renderError(target: HTMLElement, message: string): void {
  target.replaceChildren(el("div", "verdict verdict-error", message));
}
