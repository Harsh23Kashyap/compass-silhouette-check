import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";

interface Rung { k: number; silhouette: number; n_groups: number; size: number }
interface Block {
  table: string; block: number; n_rows: number; n_columns: number; raw_csv_bytes: number;
  baseline: number; sibaco: number; per_column: number;
  compass_d_best: number; compass_d_best_k: number; compass_d_lowsil: number; compass_d_lowsil_k: number;
  compass_e_best: number; compass_e_best_k: number; compass_e_lowsil: number; compass_e_lowsil_k: number;
  sweep_d: Rung[];
}
interface Table { table: string; R_d: number; half_width_95: number; n_columns: number; tie_d: boolean }
type Data = StudyData & { blocks: Block[]; tables: Table[] };

const PREFS_KEY = "compass-bench-prefs";
const MARGIN = 0.02;
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;
const bytes = (n: number) => n.toLocaleString("en-US");
const pct = (n: number, raw: number) => ((100 * n) / raw).toFixed(2);
const short = (t: string) => t.replace("measurements_", "").replace(".csv", "");
const keyOf = (b: Block) => `${b.table}#${b.block}`;

function el<K extends keyof HTMLElementTagNameMap>(tag: K, attrs: Record<string, string> = {}, text?: string): HTMLElementTagNameMap[K] {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
  if (text !== undefined) e.textContent = text;
  return e;
}
const SVG = "http://www.w3.org/2000/svg";
function svg(tag: string, attrs: Record<string, string | number>, text?: string): SVGElement {
  const e = document.createElementNS(SVG, tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, String(v));
  if (text !== undefined) e.textContent = text;
  return e;
}

function drawLadder(host: HTMLElement, b: Block, upTo: number): void {
  const rungs = b.sweep_d;
  const rowH = 18, labelW = 44, valueW = 92, w = 560, plotW = w - labelW - valueW;
  const sizes = rungs.map((r) => r.size).concat(b.per_column);
  const max = Math.max(...sizes), min = Math.min(...sizes) * 0.97;
  const x = (v: number) => labelW + ((v - min) / (max - min)) * plotW;
  const h = rungs.length * rowH + 28;
  const root = svg("svg", { viewBox: `0 0 ${w} ${h}`, width: w, height: h, role: "img", "aria-label": `COMPASS-D size for k from ${rungs[0].k} to ${rungs[rungs.length - 1].k} on ${short(b.table)} block ${b.block}; lowest-silhouette k ${b.compass_d_lowsil_k}, per-column ${bytes(b.per_column)} bytes` }) as SVGSVGElement;
  rungs.forEach((r, i) => {
    const y = 8 + i * rowH;
    const shown = r.k <= upTo;
    const chosen = r.k === b.compass_d_lowsil_k;
    root.append(svg("text", { x: labelW - 8, y: y + 12, "text-anchor": "end", class: "ax" }, `k ${r.k}`));
    root.append(svg("rect", { x: labelW, y: y + 3, width: shown ? Math.max(2, x(r.size) - labelW) : 0, height: rowH - 7, class: chosen ? "rung chosen" : "rung" }));
    if (shown) root.append(svg("text", { x: w - 4, y: y + 12, "text-anchor": "end", class: chosen ? "val chosen-ink" : "val" }, bytes(r.size)));
  });
  const px = x(b.per_column);
  root.append(svg("line", { x1: px, x2: px, y1: 4, y2: h - 20, class: "ref" }));
  root.append(svg("text", { x: Math.min(px, labelW + plotW - 4), y: h - 6, "text-anchor": "middle", class: "ax" }, "per-column"));
  host.replaceChildren(root);
}

function drawChart(host: HTMLElement, tables: Table[], selected: string): void {
  const w = 640, rowH = 40, left = 190, right = 24, top = 16;
  const h = top + tables.length * rowH + 36;
  const hi = Math.max(...tables.map((t) => t.R_d + t.half_width_95), MARGIN) * 1.1;
  const lo = Math.min(...tables.map((t) => t.R_d - t.half_width_95), 0) * 1.1;
  const x = (v: number) => left + ((v - lo) / (hi - lo)) * (w - left - right);
  const root = svg("svg", { viewBox: `0 0 ${w} ${h}`, width: w, height: h, role: "img", "aria-label": "R_d with 95 percent interval per table against the 0.02 margin" });
  for (const v of [0, MARGIN, 0.04]) {
    if (v > hi) continue;
    root.append(svg("line", { x1: x(v), x2: x(v), y1: top - 4, y2: h - 28, class: v === MARGIN ? "margin" : "grid" }));
    root.append(svg("text", { x: x(v), y: h - 10, "text-anchor": "middle", class: "ax" }, v.toFixed(2)));
  }
  tables.forEach((t, i) => {
    const y = top + i * rowH + rowH / 2;
    const sel = t.table === selected;
    root.append(svg("text", { x: left - 10, y: y + 4, "text-anchor": "end", class: sel ? "lab sel" : "lab" }, `${short(t.table)} (${t.n_columns} col)`));
    root.append(svg("line", { x1: x(t.R_d - t.half_width_95), x2: x(t.R_d + t.half_width_95), y1: y, y2: y, class: t.tie_d ? "ci" : "ci over" }));
    root.append(svg("circle", { cx: x(t.R_d), cy: y, r: sel ? 6 : 4.5, class: t.tie_d ? "dot" : "dot over" }));
    root.append(svg("text", { x: x(t.R_d), y: y - 10, "text-anchor": "middle", class: "val" }, t.R_d.toFixed(4)));
  });
  host.replaceChildren(root);
}

function manifestRows(b: Block): [string, string][] {
  const r = b.raw_csv_bytes;
  return [
    ["Rows and columns", `${bytes(b.n_rows)} rows, ${b.n_columns} columns`],
    ["Raw CSV", `${bytes(r)} bytes`],
    ["BASELINE", `${bytes(b.baseline)} bytes, ${pct(b.baseline, r)} percent of raw`],
    ["SIBACO", `${bytes(b.sibaco)} bytes, ${pct(b.sibaco, r)} percent of raw`],
    ["Per-column (our control)", `${bytes(b.per_column)} bytes, ${pct(b.per_column, r)} percent of raw`],
    ["COMPASS-D, lowest-silhouette k", `${bytes(b.compass_d_lowsil)} bytes at k ${b.compass_d_lowsil_k}`],
    ["COMPASS-D, best k", `${bytes(b.compass_d_best)} bytes at k ${b.compass_d_best_k}`],
    ["COMPASS-E, lowest-silhouette k", `${bytes(b.compass_e_lowsil)} bytes at k ${b.compass_e_lowsil_k}`],
    ["COMPASS-E, best k", `${bytes(b.compass_e_best)} bytes at k ${b.compass_e_best_k}`],
    ["Per-column against COMPASS-D (this block)", `${((b.per_column / b.compass_d_lowsil - 1) * 100).toFixed(2)} percent larger`],
  ];
}

function render(data: Data): void {
  const claims = new Map(data.claims.map((c) => [c.id, c.text]));
  document.querySelectorAll<HTMLElement>("[data-claim]").forEach((n) => { n.textContent = claims.get(n.dataset.claim!) ?? ""; });
  const list = $("#claims-list");
  list.replaceChildren(...data.claims.map((c) => el("li", {}, `${c.id}: ${c.text}`)));

  const blocks = data.blocks;
  const tables = [...new Set(blocks.map((b) => b.table))];
  const saved = readPrefs(PREFS_KEY, { block: keyOf(blocks[0]), compare: "" });
  let current = blocks.find((b) => keyOf(b) === saved.block) ?? blocks[0];
  let compare = blocks.find((b) => keyOf(b) === saved.compare);
  let upTo = current.n_columns;

  const lead = blocks.find((b) => b.table === "measurements_airquality.csv" && b.block === 0) ?? blocks[0];
  drawLadder($("#lead-ladder"), lead, lead.n_columns);

  let pb = new Playback(1, 600, () => {}, () => {});
  const playBtn = $<HTMLButtonElement>("#play");
  if (reducedMotion.matches) playBtn.hidden = true;

  function makePlayback(): void {
    pb.pause();
    const ks = current.sweep_d.map((r) => r.k);
    pb = new Playback(ks.length, 600, (i) => { upTo = ks[i]; drawEvidence(); }, (s) => { $("#playstate").textContent = s; });
  }

  function drawEvidence(): void {
    $("#case-title").textContent = `${short(current.table)}, block ${current.block}` + (compare ? `, compared with ${short(compare.table)}, block ${compare.block}` : "");
    const rows = manifestRows(current);
    const cmp = compare ? manifestRows(compare) : null;
    const dl = el("dl", { class: "manifest" + (cmp ? " two" : "") });
    if (cmp) {
      dl.append(el("dt", { class: "head" }, "Field"), el("dd", { class: "head" }, `${short(current.table)} block ${current.block}`), el("dd", { class: "head" }, `${short(compare!.table)} block ${compare!.block}`));
    }
    rows.forEach(([k, v], i) => {
      dl.append(el("dt", {}, k), el("dd", { class: "num" }, v));
      if (cmp) dl.append(el("dd", { class: "num" }, cmp[i][1]));
    });
    $("#manifest").replaceChildren(dl);
    drawLadder($("#ladder"), current, upTo);
    const rung = current.sweep_d.find((r) => r.k === upTo);
    $("#k-readout").textContent = rung ? `k ${rung.k}: ${rung.n_groups} groups formed, silhouette ${rung.silhouette.toFixed(3)}, ${bytes(rung.size)} bytes` : "";
    drawChart($("#chart"), data.tables, current.table);
  }

  function chips(): void {
    $("#tables").replaceChildren(...tables.map((t) => {
      const b = el("button", { type: "button", "data-table": short(t), "aria-pressed": String(t === current.table) }, short(t));
      b.addEventListener("click", () => { current = blocks.find((x) => x.table === t)!; select(); });
      return b;
    }));
    $("#blocks").replaceChildren(...blocks.filter((b) => b.table === current.table).map((b) => {
      const btn = el("button", { type: "button", "data-block": String(b.block), "aria-pressed": String(b === current) }, `Block ${b.block}`);
      btn.addEventListener("click", () => { current = b; select(); });
      return btn;
    }));
    const sel = $<HTMLSelectElement>("#compare");
    sel.replaceChildren(el("option", { value: "" }, "Nothing"), ...blocks.filter((b) => b !== current).map((b) => el("option", { value: keyOf(b) }, `${short(b.table)}, block ${b.block}`)));
    sel.value = compare && compare !== current ? keyOf(compare) : "";
  }

  function select(): void {
    upTo = current.n_columns;
    if (compare === current) compare = undefined;
    chips();
    makePlayback();
    drawEvidence();
    writePrefs(PREFS_KEY, { block: keyOf(current), compare: compare ? keyOf(compare) : "" });
  }

  $<HTMLSelectElement>("#compare").addEventListener("change", (e) => {
    const v = (e.target as HTMLSelectElement).value;
    compare = blocks.find((b) => keyOf(b) === v);
    drawEvidence();
    writePrefs(PREFS_KEY, { block: keyOf(current), compare: compare ? keyOf(compare) : "" });
  });
  playBtn.addEventListener("click", () => { pb.reset(); pb.play(); });
  $("#pause").addEventListener("click", () => pb.pause());
  $("#reset").addEventListener("click", () => { pb.reset(); upTo = current.n_columns; drawEvidence(); });
  $("#export").addEventListener("click", () => {
    const pick = (b: Block) => ({ table: b.table, block: b.block, raw_csv_bytes: b.raw_csv_bytes, baseline: b.baseline, sibaco: b.sibaco, per_column: b.per_column,
      compass_d_lowsil: b.compass_d_lowsil, compass_d_lowsil_k: b.compass_d_lowsil_k, compass_d_best: b.compass_d_best, compass_d_best_k: b.compass_d_best_k,
      per_column_vs_compass_d: b.per_column / b.compass_d_lowsil - 1 });
    downloadJson(`compass-${short(current.table)}-block${current.block}.json`, { selected: pick(current), compare: compare ? pick(compare) : null }, data, ["C1", "C2", "C3", "C5"]);
  });
  select();
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  status.hidden = false;
  errorBox.hidden = true;
  try {
    const data = (await loadData()) as Data;
    if (!Array.isArray(data.blocks) || !Array.isArray(data.tables)) throw new Error("missing blocks");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    status.hidden = true;
    document.querySelector<HTMLElement>("footer")!.hidden = false;
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
    document.querySelector<HTMLElement>("footer")!.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
