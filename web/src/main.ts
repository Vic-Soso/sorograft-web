import "./style.css";
import { Engine, type Report } from "./engine";
import { NETWORKS, fetchContractWasm } from "./rpc";
import { renderError, renderReport } from "./render";

type Side = "old" | "new";

const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;
const builds: Record<Side, { bytes: Uint8Array; label: string } | null> = { old: null, new: null };
let lastReport: Report | null = null;

const enginePromise = Engine.load().catch((e: Error) => {
  renderError($("#result"), e.message);
  throw e;
});

function setBuild(side: Side, bytes: Uint8Array, label: string): void {
  builds[side] = { bytes, label };
  $(`#${side}-status`).textContent = `${label} · ${(bytes.length / 1024).toFixed(1)} KB`;
  $(`#${side}-panel`).classList.add("loaded");
  void run();
}

async function run(): Promise<void> {
  const out = $("#result");
  if (!builds.old || !builds.new) return;
  const engine = await enginePromise;
  try {
    const old = engine.inspect(builds.old.bytes);
    const nw = engine.inspect(builds.new.bytes);
    lastReport = engine.check(builds.old.bytes, builds.new.bytes);
    renderReport(out, lastReport, { old, new: nw }, $<HTMLInputElement>("#show-info").checked);
    $("#download").hidden = false;
  } catch (e) {
    lastReport = null;
    $("#download").hidden = true;
    renderError(out, (e as Error).message);
  }
}

function wireSide(side: Side): void {
  const panel = $(`#${side}-panel`);
  const file = $<HTMLInputElement>(`#${side}-file`);
  file.addEventListener("change", async () => {
    const f = file.files?.[0];
    if (f) setBuild(side, new Uint8Array(await f.arrayBuffer()), f.name);
  });
  panel.addEventListener("dragover", (e) => {
    e.preventDefault();
    panel.classList.add("drag");
  });
  panel.addEventListener("dragleave", () => panel.classList.remove("drag"));
  panel.addEventListener("drop", async (e) => {
    e.preventDefault();
    panel.classList.remove("drag");
    const f = e.dataTransfer?.files[0];
    if (f) setBuild(side, new Uint8Array(await f.arrayBuffer()), f.name);
  });

  $(`#${side}-fetch`).addEventListener("submit", async (e) => {
    e.preventDefault();
    const id = $<HTMLInputElement>(`#${side}-id`).value.trim();
    const net = $<HTMLSelectElement>(`#${side}-net`).value;
    const rpc = net === "custom" ? $<HTMLInputElement>(`#${side}-rpc`).value.trim() : NETWORKS[net];
    const status = $(`#${side}-status`);
    if (!id || !rpc) return;
    status.textContent = "Fetching from the network…";
    try {
      const engine = await enginePromise;
      setBuild(side, await fetchContractWasm(engine, id, rpc), `${id.slice(0, 6)}…${id.slice(-4)} (${net})`);
    } catch (err) {
      status.textContent = (err as Error).message;
    }
  });
  $<HTMLSelectElement>(`#${side}-net`).addEventListener("change", (e) => {
    $(`#${side}-rpc`).hidden = (e.target as HTMLSelectElement).value !== "custom";
  });
}

async function loadExample(name: string): Promise<Uint8Array> {
  const res = await fetch(`examples/${name}.wasm`);
  if (!res.ok) throw new Error(`could not load the example ${name}`);
  return new Uint8Array(await res.arrayBuffer());
}

for (const side of ["old", "new"] as const) wireSide(side);

async function showExample(name: string): Promise<void> {
  try {
    setBuild("old", await loadExample("vault-v1"), "vault-v1.wasm (example)");
    setBuild("new", await loadExample(name), `${name}.wasm (example)`);
  } catch (e) {
    renderError($("#result"), (e as Error).message);
  }
}

document.querySelectorAll<HTMLButtonElement>("[data-example]").forEach((b) =>
  b.addEventListener("click", () => void showExample(b.dataset.example!)),
);

// Deep links for docs and demos: #example=safe or #example=breaking.
const linked = /^#example=(safe|breaking)$/.exec(location.hash)?.[1];
if (linked) void showExample(`vault-v2-${linked}`);

$<HTMLInputElement>("#show-info").addEventListener("change", () => void run());

$("#download").addEventListener("click", () => {
  if (!lastReport) return;
  const blob = new Blob([JSON.stringify(lastReport, null, 2)], { type: "application/json" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = "sorograft-report.json";
  a.click();
  URL.revokeObjectURL(a.href);
});
