(function(){const t=document.createElement("link").relList;if(t&&t.supports&&t.supports("modulepreload"))return;for(const r of document.querySelectorAll('link[rel="modulepreload"]'))n(r);new MutationObserver(r=>{for(const l of r)if(l.type==="childList")for(const h of l.addedNodes)h.tagName==="LINK"&&h.rel==="modulepreload"&&n(h)}).observe(document,{childList:!0,subtree:!0});function u(r){const l={};return r.integrity&&(l.integrity=r.integrity),r.referrerPolicy&&(l.referrerPolicy=r.referrerPolicy),r.crossOrigin==="use-credentials"?l.credentials="include":r.crossOrigin==="anonymous"?l.credentials="omit":l.credentials="same-origin",l}function n(r){if(r.ep)return;r.ep=!0;const l=u(r);fetch(r.href,l)}})();async function K(){const e=await fetch(new URL("data.json",document.baseURI),{cache:"no-store"});if(!e.ok)throw new Error(`HTTP ${e.status}`);const t=await e.json();if(t.schema!==1||!Array.isArray(t.claims))throw new Error("unexpected data shape");return t}function G(e,t){try{const u=localStorage.getItem(e);if(!u)return t;const n=JSON.parse(u);return typeof n=="object"&&n!==null?{...t,...n}:t}catch{return t}}function V(e,t){try{localStorage.setItem(e,JSON.stringify(t))}catch{}}function Y(e,t,u,n){const r={schema:1,package_version:u.package_version,data_sha256:u.data_sha256,claim_ids:n,exported_at:new Date().toISOString(),...t},l=new Blob([JSON.stringify(r,null,1)],{type:"application/json"}),h=document.createElement("a");h.href=URL.createObjectURL(l),h.download=e,h.click(),URL.revokeObjectURL(h.href)}const U=window.matchMedia("(prefers-reduced-motion: reduce)");class Q{constructor(t,u,n,r){this.steps=t,this.intervalMs=u,this.onStep=n,this.onState=r,document.addEventListener("visibilitychange",()=>{document.hidden&&this.pause()})}steps;intervalMs;onStep;onState;timer;step=0;play(){if(U.matches){this.jump(this.steps-1);return}this.timer===void 0&&(this.onState("playing"),this.timer=window.setInterval(()=>{if(this.step>=this.steps-1){this.stop("done");return}this.jump(this.step+1)},this.intervalMs))}pause(){this.timer!==void 0&&this.stop("paused")}reset(){this.stop("paused"),this.jump(0)}jump(t){this.step=Math.max(0,Math.min(t,this.steps-1)),this.onStep(this.step)}stop(t){window.clearInterval(this.timer),this.timer=void 0,this.onState(t)}}const b=document.querySelector("#status"),R=document.querySelector("#error"),f=document.querySelector("#app"),F="study-027-bench",H=[0,.05,.2,.5,1],$=e=>e.toLocaleString("en-US"),d=e=>e.replace(/[&<>"]/g,t=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"})[t]),Z={"aes-key-recovery-AES2-70-62-sat.knf":"aes key recovery, satisfiable bound","aes-key-recovery-AES2-70-62-unsat.knf":"aes key recovery, unsatisfiable bound","drmx-cryptogen-wolfram72_1-sat.knf":"drmx cryptogen, satisfiable bound","drmx-cryptogen-wolfram72_1-unsat.knf":"drmx cryptogen, unsatisfiable bound"},O={proximity:"Proximity",proximity_scrambled:"Scrambled Proximity",natural:"Natural",proximity_reversed:"Reversed Proximity"},S=e=>Z[e]??e,c=e=>`${e.arm}|${e.fraction}|${e.seed}`,C=e=>e.arm==="proximity"||e.arm==="proximity_scrambled";function k(e){return e.arm==="proximity_scrambled"?`Scrambled, f ${e.fraction}, seed ${e.seed}`:e.arm==="proximity"?"Proximity, f 0":O[e.arm]??e.arm}const w=e=>e.status!=="UNKNOWN",v=e=>w(e)?`${e.status} at ${$(e.conflicts)} conflicts`:`hit the ${$(e.budget)} budget`;function D(e,t){const n=[...t].sort((r,l)=>r.locality-l.locality).indexOf(e);return n<t.length/3?"low third":n<2*t.length/3?"middle third":"high third"}function m(e,t){const u=e.claims.find(n=>n.id===t);if(!u)throw new Error(`claim ${t} missing`);return d(u.text)}function ee(e){const n=Math.min(e.conflicts,e.budget)/e.budget*280;return`<svg class="wall-figure" viewBox="0 0 320 96" role="img" aria-label="One rule from zero to ${$(e.conflicts)} conflicts, stopping short of the ${$(e.budget)} conflict wall">
    <line x1="20" y1="48" x2="300" y2="48" class="track"/>
    <line x1="20" y1="48" x2="${20+n}" y2="48" class="finish-rule"/>
    <line x1="${20+n}" y1="34" x2="${20+n}" y2="62" class="finish-cap"/>
    <line x1="300" y1="12" x2="300" y2="84" class="wall-line"/>
  </svg>`}function te(e){const t=e.runs,u=e.formulas,n=t.find(w),r=$(n.budget),l=G(F,{formula:n.knf});let h=u.includes(l.formula)?l.formula:n.knf;f.innerHTML=`
  <header class="first">
    <div class="lead">
      <p class="byline">An independent study of a paper by Reeves, Filipe, Hsu, Martins and Heule</p>
      <h1>Does the order of literals inside a cardinality constraint change how hard the SAT solver works?</h1>
      <h2 class="small-head">What the paper showed, on its own benchmark set</h2>
      <p>The paper sorts the literals in each cardinality constraint before encoding it. This changes what the helper variables count, but not the number of clauses. In the authors' MaxSAT Evaluation benchmark, structure-aware orders such as Proximity let CaDiCaL solve more formulas than the natural variable order across every encoding they tested.</p>
      <h2 class="small-head">What our extension found, on four held-out formulas at a ${r} conflict budget</h2>
      <p class="finding">${m(e,"C1")}</p>
      <p><span class="label">Controls.</span> ${m(e,"C4")}</p>
      <p class="bench-action"><a class="action" href="#bench">Open the formula bench</a></p>
    </div>
    <figure class="saved sheet">
      <figcaption><span class="label">Saved example: the one finish</span></figcaption>
      ${ee(n)}
      <p class="mono">${d(S(n.knf))}</p>
      <p>${m(e,"C2")} The wall on the right is the ${r} conflict cap that the other runs hit.</p>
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
      <p>${m(e,"C6")}</p>
      <p>${m(e,"C7")}</p>
      <p>One difference in setup: on the satisfiable formula the paper's fastest order was a random one, and here it was Proximity. Our random seed is not the authors' seed.</p>
      <p class="limit">${m(e,"C11")}</p>
      <h2>Our extension, on four held-out formulas at a ${r} conflict budget</h2>
      <p>We asked whether the gain depends on keeping clause neighbours together. We randomly permuted a fraction f of the Proximity order and checked whether conflicts rise as f grows.</p>
      <p>Only one formula resolved. On it, the trend across scramble fractions was negative and small.</p>
      <p>${m(e,"C3")}</p>
      <p>${m(e,"C5")}</p>
      <p class="limit">${m(e,"C10")}</p>
      <h3>Checks on the extension run</h3>
      <p>${m(e,"C8")}</p>
      <p>${m(e,"C9")}</p>
    </article>
  </section>

  <section id="bench" class="bench" aria-labelledby="bench-title">
    <h2 id="bench-title">Formula bench: the extension runs at a ${r} conflict budget</h2>
    <p class="muted">Choose a formula and a run to inspect. Select another run for comparison, then export both as a case note checked against this page's data.</p>
    <div class="bench-controls">
      <label for="formula">Formula</label>
      <select id="formula">${u.map(a=>`<option value="${d(a)}">${d(S(a))}</option>`).join("")}</select>
      <button id="play" type="button">Walk through the f levels</button>
      <button id="pause" type="button">Pause</button>
      <p id="playstate" class="mono" aria-live="polite">paused</p>
    </div>
    <div class="bench-grid">
      <div class="sheet chart-sheet">
        <h3 id="chart-title">Conflicts used by each run, against the ${r} cap</h3>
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
      <p>${m(e,"C11")} The cohort is the four formulas shipped with the authors' repository that the baseline did not use; runs within one formula are not independent. The two aes files give the same locality for every order, so they probably share their cardinality structure; this was not checked.</p>
    </details>
    <details><summary>Evidence labels</summary>
      <ul>${e.claims.map(a=>`<li><span class="mono">${d(a.id)}</span> ${d(a.text)}</li>`).join("")}</ul>
      <p>Labels per claim are in claims.json: actual local execution, separately implemented local validation, clean rerun (for the rerun subset only) and unrun.</p>
      <p>The public package omits the run summary and solver receipts. This page checks its 60 displayed rows against the included analysis files, but it does not repeat the receipt-level validation.</p>
    </details>
    <details><summary>Not run</summary>
      <p>${m(e,"C12")}</p>
      <p>Also not run: the rest of the clean rerun, the authors' C++ Proximity tool, and the PAMO and Graph orders.</p>
    </details>
    <details><summary>Sources and licences</summary>
      <p>Paper: The Impact of Literal Sorting on Cardinality Constraint Encodings, AAAI, by Reeves, Filipe, Hsu, Martins and Heule. Code and the formulas used here: the authors' LiteralSorting repository on GitHub, MIT licence, read at commit 391b51c. Solver and encodings: python-sat with its bundled CaDiCaL. Interface review: unslop by Damir Sokolovsky, CC BY 4.0.</p>
    </details>
  </section>`;const L=f.querySelector("#formula"),x=f.querySelector("#runs"),B=f.querySelector("#evidence"),A=f.querySelector("#compare"),X=f.querySelector("#compare-table"),T=f.querySelector("#play"),M=f.querySelector("#pause"),P=f.querySelector("#playstate"),q=f.querySelector("#walk-note");L.value=h;let o,y;const g=()=>t.filter(a=>a.knf===h);function J(){const a=g();x.innerHTML=a.map(i=>{const s=Math.min(i.conflicts,i.budget)/i.budget*100;return`<li><button type="button" class="run${w(i)?" done":""}" data-key="${d(c(i))}" aria-pressed="false">
        <span class="run-name mono">${d(k(i))}</span>
        <span class="run-bar" aria-hidden="true"><span class="fill" style="width:${s}%"></span></span>
        <span class="run-out">${d(v(i))}</span>
      </button></li>`}).join(""),x.querySelectorAll("button.run").forEach(i=>i.addEventListener("click",()=>{o=a.find(s=>c(s)===i.dataset.key),c(y)===c(o)&&(y=a.find(s=>c(s)!==c(o))),E()}))}function E(){const a=g();x.querySelectorAll("button.run").forEach(s=>{const p=s.dataset.key===c(o);s.setAttribute("aria-pressed",String(p)),s.classList.toggle("selected",p)}),B.innerHTML=`
      <dt>Formula</dt><dd>${d(S(o.knf))}</dd>
      <dt>Order</dt><dd>${d(O[o.arm]??o.arm)}</dd>
      <dt>Scramble fraction</dt><dd class="mono">${C(o)?`f ${o.fraction}`:"not scrambled"}</dd>
      <dt>Seed</dt><dd class="mono">${o.arm==="proximity_scrambled"?o.seed:"none, order is fixed"}</dd>
      <dt>Outcome</dt><dd id="outcome">${d(v(o))}</dd>
      <dt>Clause-neighbour locality</dt><dd>${D(o,a)} of this formula's runs</dd>`,A.innerHTML=a.filter(s=>c(s)!==c(o)).map(s=>`<option value="${d(c(s))}"${c(s)===c(y)?" selected":""}>${d(k(s))}</option>`).join("");const i=[["Order",s=>O[s.arm]??s.arm],["Scramble fraction",s=>C(s)?`f ${s.fraction}`:"not scrambled"],["Outcome",v],["Locality",s=>D(s,a)]];X.innerHTML=`<caption class="visually-hidden">Selected run beside the compared run</caption>
      <thead><tr><th scope="col">Field</th><th scope="col">${d(k(o))}</th><th scope="col">${d(k(y))}</th></tr></thead>
      <tbody>${i.map(([s,p])=>`<tr><th scope="row">${s}</th><td>${d(p(o))}</td><td>${d(p(y))}</td></tr>`).join("")}</tbody>`}function j(a){h=a,V(F,{formula:h});const i=g();o=i.find(w)??i[0],y=i.find(s=>s.arm==="proximity"&&c(s)!==c(o))??i.find(s=>c(s)!==c(o)),J(),E(),N(null)}function N(a){if(x.querySelectorAll("button.run").forEach(p=>{const I=g().find(z=>c(z)===p.dataset.key);p.classList.toggle("lit",a!==null&&C(I)&&I.fraction===a)}),a===null){q.textContent="";return}const i=g().filter(p=>C(p)&&p.fraction===a),s=i.filter(p=>!w(p)).length;q.textContent=`f ${a}: ${s===i.length?"every run at this level hit the budget":"one run at this level finished"}`}L.addEventListener("change",()=>j(L.value)),A.addEventListener("change",()=>{y=g().find(a=>c(a)===A.value),E()}),f.querySelector("#export").addEventListener("click",()=>{Y(`case-note-${o.knf.replace(/\.knf$/,"")}.json`,{kind:"case-note",formula:S(o.knf),runs:[o,y],outcome_text:[v(o),v(y)]},e,["C1","C2","C4","C5"])});const _=new Q(H.length,900,a=>N(H[a]),a=>{P.textContent=a});T.addEventListener("click",()=>_.play()),M.addEventListener("click",()=>_.pause()),U.matches&&(T.hidden=!0,M.hidden=!0,P.textContent="walk-through off under reduced motion; every run is shown"),j(h)}async function W(){b.setAttribute("aria-busy","true"),b.classList.remove("visually-hidden"),b.textContent="Loading saved results",R.hidden=!0;try{const e=await K();if(!Array.isArray(e.runs)||!Array.isArray(e.formulas))throw new Error("runs missing");te(e),f.hidden=!1,f.setAttribute("data-ready",""),b.setAttribute("aria-busy","false"),b.textContent="Data loaded",b.classList.add("visually-hidden")}catch{b.setAttribute("aria-busy","false"),b.textContent="",R.hidden=!1}}document.querySelector("#retry").addEventListener("click",()=>{W()});W();
