import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";

interface Run { knf: string; arm: string; seed: number; fraction: number; budget: number; status: string; conflicts: number; locality: number }

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const PREFS = "study-027-bench";
const LEVELS = [0, 0.05, 0.2, 0.5, 1];

const fmt = (n: number) => n.toLocaleString("en-US");
const esc = (s: string) => s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]!);

const FORMULA_NAMES: Record<string, string> = {
  "aes-key-recovery-AES2-70-62-sat.knf": "aes key recovery, satisfiable bound",
  "aes-key-recovery-AES2-70-62-unsat.knf": "aes key recovery, unsatisfiable bound",
  "drmx-cryptogen-wolfram72_1-sat.knf": "drmx cryptogen, satisfiable bound",
  "drmx-cryptogen-wolfram72_1-unsat.knf": "drmx cryptogen, unsatisfiable bound",
};
const ARM_NAMES: Record<string, string> = { proximity: "Proximity", proximity_scrambled: "Scrambled Proximity", natural: "Natural", proximity_reversed: "Reversed Proximity" };

const formulaName = (k: string) => FORMULA_NAMES[k] ?? k;
const runKey = (r: Run) => `${r.arm}|${r.fraction}|${r.seed}`;
const usesF = (r: Run) => r.arm === "proximity" || r.arm === "proximity_scrambled";
function runLabel(r: Run): string {
  if (r.arm === "proximity_scrambled") return `Scrambled, f ${r.fraction}, seed ${r.seed}`;
  if (r.arm === "proximity") return "Proximity, f 0";
  return ARM_NAMES[r.arm] ?? r.arm;
}
const finished = (r: Run) => r.status !== "UNKNOWN";
const outcome = (r: Run) => (finished(r) ? `${r.status} at ${fmt(r.conflicts)} conflicts` : `hit the ${fmt(r.budget)} budget`);

function localityThird(r: Run, runs: Run[]): string {
  const sorted = [...runs].sort((a, b) => a.locality - b.locality);
  const i = sorted.indexOf(r);
  return i < runs.length / 3 ? "low third" : i < (2 * runs.length) / 3 ? "middle third" : "high third";
}

function claim(data: StudyData, id: string): string {
  const c = data.claims.find((x) => x.id === id);
  if (!c) throw new Error(`claim ${id} missing`);
  return esc(c.text);
}

function wallSvg(r: Run): string {
  const w = 320, wallX = 300, len = Math.min(r.conflicts, r.budget) / r.budget * (wallX - 20);
  return `<svg class="wall-figure" viewBox="0 0 ${w} 96" role="img" aria-label="One rule from zero to ${fmt(r.conflicts)} conflicts, stopping short of the ${fmt(r.budget)} conflict wall">
    <line x1="20" y1="48" x2="${wallX}" y2="48" class="track"/>
    <line x1="20" y1="48" x2="${20 + len}" y2="48" class="finish-rule"/>
    <line x1="${20 + len}" y1="34" x2="${20 + len}" y2="62" class="finish-cap"/>
    <line x1="${wallX}" y1="12" x2="${wallX}" y2="84" class="wall-line"/>
  </svg>`;
}

function render(data: StudyData): void {
  const runs = data.runs as Run[];
  const formulas = data.formulas as string[];
  const finish = runs.find(finished)!;
  const budget = fmt(finish.budget);
  const prefs = readPrefs(PREFS, { formula: finish.knf });
  let formula = formulas.includes(prefs.formula) ? prefs.formula : finish.knf;

  app.innerHTML = `
  <header class="first">
    <div class="lead">
      <p class="byline">An independent study of a paper by Reeves, Filipe, Hsu, Martins and Heule</p>
      <h1>Does the order of literals inside a cardinality constraint change how hard the SAT solver works?</h1>
      <h2 class="small-head">What the paper showed, on its own benchmark set</h2>
      <p>The paper sorts the literals in each cardinality constraint before encoding it. This changes what the helper variables count, but not the number of clauses. In the authors' MaxSAT Evaluation benchmark, structure-aware orders such as Proximity let CaDiCaL solve more formulas than the natural variable order across every encoding they tested.</p>
      <h2 class="small-head">What our extension found, on four held-out formulas at a ${budget} conflict budget</h2>
      <p class="finding">${claim(data, "C1")}</p>
      <p><span class="label">Controls.</span> ${claim(data, "C4")}</p>
      <p class="bench-action"><a class="action" href="#bench">Open the formula bench</a></p>
    </div>
    <figure class="saved sheet">
      <figcaption><span class="label">Saved example: the one finish</span></figcaption>
      ${wallSvg(finish)}
      <p class="mono">${esc(formulaName(finish.knf))}</p>
      <p>${claim(data, "C2")} The wall on the right is the ${budget} conflict cap that the other runs hit.</p>
    </figure>
  </header>

  <section class="halves" aria-label="The paper and our study">
    <article class="half sheet">
      <h2>The paper, on MaxSAT Evaluation formulas with its own tools</h2>
      <h3>What it set out to do</h3>
      <p>Test whether the order of the literals inside an at-least-k or at-most-k constraint changes how many formulas a CDCL solver finishes, when every other part of the pipeline stays fixed.</p>
      <h3>Its method in plain terms</h3>
      <p>Proximity starts with the most frequent variable. It then favors variables that share clauses with variables already placed, keeping related literals close in the order. The paper compares this order with the natural order, an occurrence-count order and random orders. Each is encoded with PySAT and solved with CaDiCaL.</p>
      <h3>What it reported</h3>
      <p>Proximity and its variants solved more formulas than the natural order on every encoding type tested, and picking a good order often mattered more than picking the encoding. The authors attribute the gain to clause coverage. Nearby literals share clauses, so lower nodes in the encoding count related variables.</p>
    </article>
    <article class="half sheet">
      <h2>Our reproduction, on two development formulas at a 200,000 conflict budget</h2>
      <p>${claim(data, "C6")}</p>
      <p>${claim(data, "C7")}</p>
      <p>One difference in setup: on the satisfiable formula the paper's fastest order was a random one, and here it was Proximity. Our random seed is not the authors' seed.</p>
      <p class="limit">${claim(data, "C11")}</p>
      <h2>Our extension, on four held-out formulas at a ${budget} conflict budget</h2>
      <p>We asked whether the gain depends on keeping clause neighbours together. We randomly permuted a fraction f of the Proximity order and checked whether conflicts rise as f grows.</p>
      <p>Only one formula resolved. On it, the trend across scramble fractions was negative and small.</p>
      <p>${claim(data, "C3")}</p>
      <p>${claim(data, "C5")}</p>
      <p class="limit">${claim(data, "C10")}</p>
      <h3>Checks on the extension run</h3>
      <p>${claim(data, "C8")}</p>
      <p>${claim(data, "C9")}</p>
    </article>
  </section>

  <section id="bench" class="bench" aria-labelledby="bench-title">
    <h2 id="bench-title">Formula bench: the extension runs at a ${budget} conflict budget</h2>
    <p class="muted">Choose a formula and a run to inspect. Select another run for comparison, then export both as a case note checked against this page's data.</p>
    <div class="bench-controls">
      <label for="formula">Formula</label>
      <select id="formula">${formulas.map((k) => `<option value="${esc(k)}">${esc(formulaName(k))}</option>`).join("")}</select>
      <button id="play" type="button">Walk through the f levels</button>
      <button id="pause" type="button">Pause</button>
      <p id="playstate" class="mono" aria-live="polite">paused</p>
    </div>
    <div class="bench-grid">
      <div class="sheet chart-sheet">
        <h3 id="chart-title">Conflicts used by each run, against the ${budget} cap</h3>
        <p class="muted">Each rule runs from zero conflicts to the wall at the right. A rule that ends at the wall hit the budget.</p>
        <div class="scroll-region" role="region" aria-labelledby="chart-title" tabindex="0">
          <ol id="runs" class="run-list"></ol>
        </div>
        <p id="walk-note" class="muted"></p>
      </div>
      <div class="sheet evidence-sheet">
        <h3>Evidence for the selected run</h3>
        <dl id="evidence" class="pair-list"></dl>
        <label for="compare">Compare with</label>
        <select id="compare"></select>
        <div class="scroll-region" role="region" aria-label="Comparison of the two runs" tabindex="0">
          <table id="compare-table"></table>
        </div>
        <button id="export" type="button" class="primary">Export case note</button>
        <p class="muted">The export carries the package version, the data sha256 and claim ids C1, C2, C4 and C5.</p>
      </div>
    </div>
  </section>

  <section class="disclosures" aria-label="Methods, evidence and sources">
    <details><summary>Methods and limits</summary>
      <p>Orders: Proximity, scrambled Proximity at f of 0.05, 0.2, 0.5 and 1.0 with seeds 11, 12 and 13, Natural, and reversed Proximity, on each of the four formulas. Encoding: PySAT kmtotalizer. Solver: CaDiCaL from python-sat with a conflict budget per run. Locality is the mean position gap between cardinality variables that share a clause; the bench shows it as the third of that formula's runs it falls in, not as a number.</p>
      <p>${claim(data, "C11")} The cohort is the four formulas shipped with the authors' repository that the baseline did not use; runs within one formula are not independent. The two aes files give the same locality for every order, so they probably share their cardinality structure; this was not checked.</p>
    </details>
    <details><summary>Evidence labels</summary>
      <ul>${data.claims.map((c) => `<li><span class="mono">${esc(c.id)}</span> ${esc(c.text)}</li>`).join("")}</ul>
      <p>Labels per claim are in claims.json: actual local execution, separately implemented local validation, clean rerun (for the rerun subset only) and unrun.</p>
      <p>The public package omits the run summary and solver receipts. This page checks its 60 displayed rows against the included analysis files, but it does not repeat the receipt-level validation.</p>
    </details>
    <details><summary>Not run</summary>
      <p>${claim(data, "C12")}</p>
      <p>Also not run: the rest of the clean rerun, the authors' C++ Proximity tool, and the PAMO and Graph orders.</p>
    </details>
    <details><summary>Sources and licences</summary>
      <p>Paper: The Impact of Literal Sorting on Cardinality Constraint Encodings, AAAI, by Reeves, Filipe, Hsu, Martins and Heule. Code and the formulas used here: the authors' LiteralSorting repository on GitHub, MIT licence, read at commit 391b51c. Solver and encodings: python-sat with its bundled CaDiCaL. Interface review: unslop by Damir Sokolovsky, CC BY 4.0.</p>
    </details>
  </section>`;

  const select = app.querySelector<HTMLSelectElement>("#formula")!;
  const list = app.querySelector<HTMLOListElement>("#runs")!;
  const evidence = app.querySelector<HTMLElement>("#evidence")!;
  const compare = app.querySelector<HTMLSelectElement>("#compare")!;
  const table = app.querySelector<HTMLTableElement>("#compare-table")!;
  const playBtn = app.querySelector<HTMLButtonElement>("#play")!;
  const pauseBtn = app.querySelector<HTMLButtonElement>("#pause")!;
  const playState = app.querySelector<HTMLElement>("#playstate")!;
  const walkNote = app.querySelector<HTMLElement>("#walk-note")!;
  select.value = formula;

  let selected: Run;
  let other: Run;
  const formulaRuns = () => runs.filter((r) => r.knf === formula);

  function drawRuns(): void {
    const fr = formulaRuns();
    list.innerHTML = fr.map((r) => {
      const pct = (Math.min(r.conflicts, r.budget) / r.budget) * 100;
      return `<li><button type="button" class="run${finished(r) ? " done" : ""}" data-key="${esc(runKey(r))}" aria-pressed="false">
        <span class="run-name mono">${esc(runLabel(r))}</span>
        <span class="run-bar" aria-hidden="true"><span class="fill" style="width:${pct}%"></span></span>
        <span class="run-out">${esc(outcome(r))}</span>
      </button></li>`;
    }).join("");
    list.querySelectorAll<HTMLButtonElement>("button.run").forEach((b) => b.addEventListener("click", () => {
      selected = fr.find((r) => runKey(r) === b.dataset.key)!;
      if (runKey(other) === runKey(selected)) other = fr.find((r) => runKey(r) !== runKey(selected))!;
      drawSelection();
    }));
  }

  function drawSelection(): void {
    const fr = formulaRuns();
    list.querySelectorAll<HTMLButtonElement>("button.run").forEach((b) => {
      const on = b.dataset.key === runKey(selected);
      b.setAttribute("aria-pressed", String(on));
      b.classList.toggle("selected", on);
    });
    evidence.innerHTML = `
      <dt>Formula</dt><dd>${esc(formulaName(selected.knf))}</dd>
      <dt>Order</dt><dd>${esc(ARM_NAMES[selected.arm] ?? selected.arm)}</dd>
      <dt>Scramble fraction</dt><dd class="mono">${usesF(selected) ? `f ${selected.fraction}` : "not scrambled"}</dd>
      <dt>Seed</dt><dd class="mono">${selected.arm === "proximity_scrambled" ? selected.seed : "none, order is fixed"}</dd>
      <dt>Outcome</dt><dd id="outcome">${esc(outcome(selected))}</dd>
      <dt>Clause-neighbour locality</dt><dd>${localityThird(selected, fr)} of this formula's runs</dd>`;
    compare.innerHTML = fr.filter((r) => runKey(r) !== runKey(selected))
      .map((r) => `<option value="${esc(runKey(r))}"${runKey(r) === runKey(other) ? " selected" : ""}>${esc(runLabel(r))}</option>`).join("");
    const rows: [string, (r: Run) => string][] = [
      ["Order", (r) => ARM_NAMES[r.arm] ?? r.arm],
      ["Scramble fraction", (r) => (usesF(r) ? `f ${r.fraction}` : "not scrambled")],
      ["Outcome", outcome],
      ["Locality", (r) => localityThird(r, fr)],
    ];
    table.innerHTML = `<caption class="visually-hidden">Selected run beside the compared run</caption>
      <thead><tr><th scope="col">Field</th><th scope="col">${esc(runLabel(selected))}</th><th scope="col">${esc(runLabel(other))}</th></tr></thead>
      <tbody>${rows.map(([n, f]) => `<tr><th scope="row">${n}</th><td>${esc(f(selected))}</td><td>${esc(f(other))}</td></tr>`).join("")}</tbody>`;
  }

  function setFormula(k: string): void {
    formula = k;
    writePrefs(PREFS, { formula });
    const fr = formulaRuns();
    selected = fr.find(finished) ?? fr[0];
    other = fr.find((r) => r.arm === "proximity" && runKey(r) !== runKey(selected)) ?? fr.find((r) => runKey(r) !== runKey(selected))!;
    drawRuns();
    drawSelection();
    highlight(null);
  }

  function highlight(level: number | null): void {
    list.querySelectorAll<HTMLButtonElement>("button.run").forEach((b) => {
      const r = formulaRuns().find((x) => runKey(x) === b.dataset.key)!;
      b.classList.toggle("lit", level !== null && usesF(r) && r.fraction === level);
    });
    if (level === null) { walkNote.textContent = ""; return; }
    const n = formulaRuns().filter((r) => usesF(r) && r.fraction === level);
    const hit = n.filter((r) => !finished(r)).length;
    walkNote.textContent = `f ${level}: ${hit === n.length ? "every run at this level hit the budget" : "one run at this level finished"}`;
  }

  select.addEventListener("change", () => setFormula(select.value));
  compare.addEventListener("change", () => {
    other = formulaRuns().find((r) => runKey(r) === compare.value)!;
    drawSelection();
  });
  app.querySelector("#export")!.addEventListener("click", () => {
    downloadJson(`case-note-${selected.knf.replace(/\.knf$/, "")}.json`, {
      kind: "case-note",
      formula: formulaName(selected.knf),
      runs: [selected, other],
      outcome_text: [outcome(selected), outcome(other)],
    }, data, ["C1", "C2", "C4", "C5"]);
  });

  const playback = new Playback(LEVELS.length, 900, (i) => highlight(LEVELS[i]), (s) => { playState.textContent = s; });
  playBtn.addEventListener("click", () => playback.play());
  pauseBtn.addEventListener("click", () => playback.pause());
  if (reducedMotion.matches) {
    playBtn.hidden = true;
    pauseBtn.hidden = true;
    playState.textContent = "walk-through off under reduced motion; every run is shown";
  }

  setFormula(formula);
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.classList.remove("visually-hidden");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = await loadData();
    if (!Array.isArray(data.runs) || !Array.isArray(data.formulas)) throw new Error("runs missing");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Data loaded";
    status.classList.add("visually-hidden");
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
