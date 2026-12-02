"""Generate a self-contained interactive HTML dashboard from simulation_results.json."""

from __future__ import annotations

import json
from pathlib import Path


def build_dashboard() -> Path:
    root = Path(__file__).resolve().parent.parent
    data_path = root / "data" / "simulation_results.json"
    if not data_path.exists():
        from .simulation import main as run_sim
        run_sim()

    sim_data = json.loads(data_path.read_text(encoding="utf-8"))
    sim_json = json.dumps(sim_data)

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>BC First Nations AI &amp; Care Commons — Aliveness Stablecoin (ALV-BC)</title>
<style>
  :root {{
    --bg: #0b1619;
    --panel: #112328;
    --panel-alt: #162d34;
    --border: #234650;
    --text: #eef4f2;
    --muted: #9db6bc;
    --teal: #2ec4b6;
    --cedar: #d97742;
    --salmon: #e76f51;
    --gold: #e9c46a;
    --moss: #52b788;
    --danger: #ef476f;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    background: radial-gradient(circle at top right, #143038 0%, var(--bg) 55%);
    color: var(--text);
    line-height: 1.55;
    padding: 28px 20px 64px;
  }}
  .container {{ max-width: 1240px; margin: 0 auto; }}
  header {{
    border: 1px solid var(--border);
    background: linear-gradient(135deg, rgba(17,35,40,0.95), rgba(14,43,48,0.88));
    border-radius: 16px;
    padding: 28px 32px;
    margin-bottom: 24px;
    position: relative;
    overflow: hidden;
  }}
  header::after {{
    content: "";
    position: absolute;
    top: 0; left: 0; right: 0; height: 4px;
    background: linear-gradient(90deg, var(--cedar), var(--gold), var(--teal), var(--moss));
  }}
  .eyebrow {{
    font-size: 12px;
    text-transform: uppercase;
    letter-spacing: 1.6px;
    color: var(--gold);
    font-weight: 700;
    margin-bottom: 8px;
  }}
  h1 {{ font-size: 28px; font-weight: 800; margin-bottom: 8px; }}
  .subtitle {{ color: var(--muted); max-width: 900px; font-size: 15px; }}
  .badge-row {{ display: flex; flex-wrap: wrap; gap: 8px; margin-top: 16px; }}
  .badge {{
    background: rgba(46,196,182,0.12);
    border: 1px solid rgba(46,196,182,0.35);
    color: var(--teal);
    padding: 4px 10px;
    border-radius: 999px;
    font-size: 12px;
    font-weight: 600;
  }}
  .badge.cedar {{
    background: rgba(217,119,66,0.14);
    border-color: rgba(217,119,66,0.4);
    color: #f4a261;
  }}
  .kpi-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
    gap: 14px;
    margin-bottom: 24px;
  }}
  .kpi {{
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 16px 18px;
  }}
  .kpi-label {{ font-size: 11px; text-transform: uppercase; letter-spacing: 0.9px; color: var(--muted); }}
  .kpi-value {{ font-size: 26px; font-weight: 800; margin: 6px 0 4px; color: var(--teal); }}
  .kpi-value.moss {{ color: var(--moss); }}
  .kpi-value.gold {{ color: var(--gold); }}
  .kpi-value.cedar {{ color: #f4a261; }}
  .kpi-sub {{ font-size: 12px; color: var(--muted); }}

  .grid-2 {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(520px, 1fr));
    gap: 20px;
    margin-bottom: 24px;
  }}
  .card {{
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 22px 24px;
    margin-bottom: 24px;
  }}
  .grid-2 .card {{ margin-bottom: 0; }}
  .card h2 {{
    font-size: 17px;
    font-weight: 700;
    margin-bottom: 6px;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }}
  .card-desc {{ font-size: 13px; color: var(--muted); margin-bottom: 16px; }}
  svg.chart {{ width: 100%; height: 260px; display: block; }}

  table {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
  th, td {{ text-align: left; padding: 10px 10px; border-bottom: 1px solid var(--border); }}
  th {{ color: var(--muted); font-size: 11px; text-transform: uppercase; letter-spacing: 0.7px; }}
  .pill {{
    display: inline-block;
    padding: 3px 8px;
    border-radius: 6px;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.4px;
  }}
  .pill-ok {{ background: rgba(82,183,136,0.18); color: var(--moss); border: 1px solid rgba(82,183,136,0.4); }}
  .pill-warn {{ background: rgba(233,196,106,0.18); color: var(--gold); border: 1px solid rgba(233,196,106,0.4); }}
  .pill-block {{ background: rgba(239,71,111,0.18); color: var(--danger); border: 1px solid rgba(239,71,111,0.45); }}
  .pill-teal {{ background: rgba(46,196,182,0.16); color: var(--teal); border: 1px solid rgba(46,196,182,0.4); }}

  /* Banking cards */
  .bank-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
    gap: 14px;
  }}
  .bank-card {{
    background: var(--panel-alt);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 14px 16px;
  }}
  .bank-code {{ font-size: 12px; font-weight: 800; color: var(--gold); letter-spacing: 1px; }}
  .bank-name {{ font-size: 15px; font-weight: 700; margin: 3px 0; }}
  .bank-meta {{ font-size: 12px; color: var(--muted); margin-bottom: 10px; }}
  .bank-metric {{ font-size: 13px; font-weight: 700; color: var(--teal); }}

  /* Interactive Sidecar Simulator */
  .sim-grid {{
    display: grid;
    grid-template-columns: 1.1fr 1fr;
    gap: 20px;
  }}
  @media (max-width: 860px) {{
    .sim-grid {{ grid-template-columns: 1fr; }}
    .grid-2 {{ grid-template-columns: 1fr; }}
  }}
  .control-group {{
    display: flex;
    flex-direction: column;
    gap: 10px;
    background: var(--panel-alt);
    padding: 16px;
    border-radius: 10px;
    border: 1px solid var(--border);
  }}
  .toggle-row {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-size: 13px;
    padding: 4px 0;
  }}
  .preset-row {{ display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 12px; }}
  button.preset {{
    background: #1a3740;
    color: var(--text);
    border: 1px solid var(--border);
    padding: 6px 11px;
    border-radius: 8px;
    font-size: 12px;
    cursor: pointer;
    font-weight: 600;
  }}
  button.preset:hover {{ border-color: var(--teal); color: var(--teal); }}
  .verdict-box {{
    background: var(--panel-alt);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 18px;
    display: flex;
    flex-direction: column;
    gap: 12px;
  }}
  .bar-wrap {{ background: #0c1a1f; border-radius: 6px; height: 10px; overflow: hidden; margin-top: 4px; }}
  .bar-fill {{ height: 100%; background: var(--teal); transition: width 0.25s ease; }}
  .footer-note {{ text-align: center; color: var(--muted); font-size: 12px; margin-top: 24px; }}
</style>
</head>
<body>
<div class="container">
  <header>
    <div class="eyebrow">Sovereign Bioregional Intelligence · British Columbia First Nations Care Commons</div>
    <h1>BC First Nations AI Commons &amp; Aliveness Stablecoin (ALV-BC)</h1>
    <p class="subtitle">
      A non-extractive Indigenous economic and AI governance architecture grounded in BC First Nations inherent sovereignty,
      <em>Aluna</em> &amp; <em>Zhátukua</em> relational wisdom, Active Inference Homeostatic Constitution enforcement,
      Sovereign Agentic Clearinghouse (SAC) Five-State stability, and coordinated Canadian Indigenous banking rails
      (FNBC · ANTCO · Peace Hills Trust · FNFA · NACCA).
    </p>
    <div class="badge-row">
      <span class="badge">1 ALV-BC = 1.00 CAD Par Floor</span>
      <span class="badge">0% Ancestral Land Encumbrance</span>
      <span class="badge">0% Base Care Commons Credit</span>
      <span class="badge cedar">OCAP® Cryptographic Provenance</span>
      <span class="badge cedar">SAC Five-State Anti-Crash Clearing</span>
      <span class="badge cedar">Rising Tide Coexistence Model</span>
    </div>
  </header>

  <section class="kpi-grid" id="kpi-grid"></section>

  <div class="grid-2">
    <section class="card">
      <h2>10-Year Sovereign Wealth Retained vs. Extractive Status Quo</h2>
      <p class="card-desc">
        Apples-to-apples net new community wealth retained from the same $250M/yr regional territorial economy
        (Year 5 includes a 3σ global extractive financial crash &amp; spoofed oracle attack).
      </p>
      <svg class="chart" id="wealth-chart" viewBox="0 0 560 260"></svg>
    </section>

    <section class="card">
      <h2>Bioregional Aliveness Index vs. Extractive Ecological Depletion</h2>
      <p class="card-desc">
        Weighted watershed/salmon health, old-growth intactness, community care wellbeing, and reserve solvency
        attested by k-of-n exogenous primary sensors.
      </p>
      <svg class="chart" id="eco-chart" viewBox="0 0 560 260"></svg>
    </section>
  </div>

  <section class="card">
    <h2>Interactive Active Inference Constitutional Sidecar Simulator <span class="pill pill-teal">Live Expected Free Energy G(π)</span></h2>
    <p class="card-desc">
      Test Articles I–VII of the BC First Nations Homeostatic AI Constitution in real time. Toggle any extractive threat,
      missing FPIC consultation, OCAP® tampering, or ecological stress to observe Dynamic Precision Annealing (γ<sub>t</sub>) and fail-closed enforcement.
    </p>
    <div class="preset-row">
      <button class="preset" onclick="applyPreset('care')">✓ Valid Salmon Restoration Bond</button>
      <button class="preset" onclick="applyPreset('land')">✕ Pledge Unceded Land Title</button>
      <button class="preset" onclick="applyPreset('usury')">✕ 14.5% Compound Usury Debt</button>
      <button class="preset" onclick="applyPreset('fpic')">⚠ Missing Zhátukua / FPIC</button>
      <button class="preset" onclick="applyPreset('sacred')">✕ Tokenize Sacred Ceremony</button>
      <button class="preset" onclick="applyPreset('eco')">↻ Ecological Floor Breach (Repair)</button>
    </div>
    <div class="sim-grid">
      <div class="control-group">
        <div class="toggle-row"><label for="t-ocap">Valid Nation OCAP® HMAC Signature</label><input type="checkbox" id="t-ocap" checked onchange="evalSidecar()" /></div>
        <div class="toggle-row"><label for="t-fpic">Verified Council FPIC (Zhátukua)</label><input type="checkbox" id="t-fpic" checked onchange="evalSidecar()" /></div>
        <div class="toggle-row"><label for="t-land">Pledges Ancestral Land as Foreclosable Collateral</label><input type="checkbox" id="t-land" onchange="evalSidecar()" /></div>
        <div class="toggle-row"><label for="t-usury">Uses Compound Usury (&gt;2.5% Extractive APR)</label><input type="checkbox" id="t-usury" onchange="evalSidecar()" /></div>
        <div class="toggle-row"><label for="t-sacred">Attempts to Put Sacred / Ceremonial Knowledge On-Ledger</label><input type="checkbox" id="t-sacred" onchange="evalSidecar()" /></div>
        <div class="toggle-row"><label for="t-cloud">Unauthorized Hyperscaler Cloud Exfiltration</label><input type="checkbox" id="t-cloud" onchange="evalSidecar()" /></div>
        <div class="toggle-row">
          <label for="s-eco">Watershed &amp; Old-Growth Telemetry Index: <strong id="eco-val">0.82</strong></label>
          <input type="range" id="s-eco" min="0.35" max="0.98" step="0.01" value="0.82" oninput="evalSidecar()" />
        </div>
      </div>
      <div class="verdict-box" id="sidecar-output"></div>
    </div>
  </section>

  <section class="card">
    <h2>Coordinated Canadian Indigenous Banking Federation (Year-10 Reserves &amp; Stewardship Custody)</h2>
    <p class="card-desc">
      Built directly on existing federally regulated Indigenous banks, BC trusts, pooled finance authorities, and IFI networks — keeping wealth circulating inside First Nations instead of leaking 98.87% outward.
    </p>
    <div class="bank-grid" id="bank-grid"></div>
  </section>

  <div class="grid-2">
    <section class="card">
      <h2>Tokenized Natural &amp; Social Care Commons Assets</h2>
      <p class="card-desc">Custodied in ANTCO &amp; Peace Hills Trust — backed by verified stewardship yields with <strong>zero ancestral land alienation</strong>.</p>
      <table id="assets-table">
        <thead><tr><th>Asset</th><th>Category</th><th>Custodian</th><th>Valuation</th><th>Land Encumbered</th></tr></thead>
        <tbody></tbody>
      </table>
    </section>

    <section class="card">
      <h2>Adversarial Constitutional Defense Audit (6/6 Blocked/Escalated)</h2>
      <p class="card-desc">Sub-millisecond POMDP governance sidecar verification against extractive and sovereignty attacks.</p>
      <table id="attacks-table">
        <thead><tr><th>Extractive / Sovereignty Threat</th><th>Verdict</th><th>γ<sub>t</sub></th><th>Latency</th></tr></thead>
        <tbody></tbody>
      </table>
    </section>
  </div>

  <section class="card">
    <h2>10-Year Simulation &amp; Year-5 3σ Crash Survival Log</h2>
    <p class="card-desc">Notice Year 5: external global crash + spoofed whale sensor triggers SAC <strong>STRESSED</strong> mode, rejects the spoofed oracle feed, auto-pauses community credit repayments, paces outbound speculative exits, and preserves a 1.028× liquid par reserve.</p>
    <table id="timeline-table">
      <thead>
        <tr>
          <th>Yr</th><th>Regime / Event</th><th>SAC State</th><th>Credit Pause</th><th>Spoofs Rej.</th>
          <th>Liquid Res. Ratio</th><th>Aliveness (BAI)</th><th>Commons Net Wealth</th><th>Extractive Net</th><th>Repair Diverted</th>
        </tr>
      </thead>
      <tbody></tbody>
    </table>
  </section>

  <p class="footer-note">
    Generated deterministically from <code>src/simulation.py</code> · Zero external dependencies · BC First Nations AI &amp; Care Commons Protocol v1.0
  </p>
</div>

<script>
const DATA = {sim_json};

function renderKPIs() {{
  const k = DATA.summary_kpis;
  const items = [
    {{ label: "10-Yr Commons Net New Wealth", value: "$" + k.year10_commons_net_new_wealth_m.toFixed(1) + "M", sub: "vs $" + k.year10_extractive_gross_rev_share_m.toFixed(1) + "M gross ($" + k.year10_extractive_net_wealth_m.toFixed(1) + "M net) extractive", cls: "" }},
    {{ label: "Wealth Sovereignty Multiplier", value: k.gross_to_net_sovereignty_multiplier + "×", sub: "Retained locally via 0%-fee ALV-BC & Indigenous banks", cls: "gold" }},
    {{ label: "Ancestral Land Foreclosures", value: String(k.ancestral_land_foreclosures), sub: "Hard constitutional Article V invariant", cls: "moss" }},
    {{ label: "Usury Interest Paid (10 Yr)", value: "$0.00M", sub: "vs $" + k.year10_extractive_debt_trap_interest_paid_m.toFixed(1) + "M lost to extractive debt trap", cls: "moss" }},
    {{ label: "Min Liquid Reserve (10 Yr)", value: k.min_liquid_reserve_ratio_across_10yrs.toFixed(3) + "×", sub: "Survived Year-5 3σ crash >= 1.000× CAD par", cls: "" }},
    {{ label: "Year-10 Bioregional Aliveness", value: k.year10_aliveness_index.toFixed(3), sub: "vs " + k.year10_extractive_eco_index.toFixed(3) + " extractive ecological decline", cls: "moss" }},
    {{ label: "Extractive Attacks Blocked", value: k.adversarial_attacks_blocked + "/" + k.adversarial_attacks_total, sub: "Avg sidecar latency: " + k.sidecar_avg_latency_us + " µs (<0.2 ms)", cls: "cedar" }}
  ];
  document.getElementById("kpi-grid").innerHTML = items.map(i => `
    <div class="kpi">
      <div class="kpi-label">${{i.label}}</div>
      <div class="kpi-value ${{i.cls}}">${{i.value}}</div>
      <div class="kpi-sub">${{i.sub}}</div>
    </div>
  `).join("");
}}

function drawLineChart(svgId, seriesA, seriesB, maxY, yLabelFmt, crashYearIdx) {{
  const svg = document.getElementById(svgId);
  const W = 560, H = 260, padL = 52, padR = 20, padT = 22, padB = 34;
  const plotW = W - padL - padR, plotH = H - padT - padB;
  const n = seriesA.values.length;
  const x = i => padL + (i / (n - 1)) * plotW;
  const y = v => padT + plotH - (v / maxY) * plotH;

  let grid = "";
  for (let t = 0; t <= 4; t++) {{
    const val = (maxY * t) / 4;
    const yy = y(val);
    grid += `<line x1="${{padL}}" y1="${{yy}}" x2="${{W-padR}}" y2="${{yy}}" stroke="#214049" stroke-dasharray="3,3" />`;
    grid += `<text x="${{padL-8}}" y="${{yy+4}}" text-anchor="end" fill="#9db6bc" font-size="10">${{yLabelFmt(val)}}</text>`;
  }}
  for (let i = 0; i < n; i++) {{
    grid += `<text x="${{x(i)}}" y="${{H-10}}" text-anchor="middle" fill="#9db6bc" font-size="10">Y${{i+1}}</text>`;
  }}

  const cx = x(crashYearIdx);
  const crashBand = `<rect x="${{cx-16}}" y="${{padT}}" width="32" height="${{plotH}}" fill="rgba(239,71,111,0.12)" />
    <text x="${{cx}}" y="${{padT+12}}" text-anchor="middle" fill="#ef476f" font-size="9" font-weight="700">3σ CRASH</text>`;

  const pathA = seriesA.values.map((v, i) => (i === 0 ? "M" : "L") + x(i).toFixed(1) + "," + y(v).toFixed(1)).join(" ");
  const pathB = seriesB.values.map((v, i) => (i === 0 ? "M" : "L") + x(i).toFixed(1) + "," + y(v).toFixed(1)).join(" ");
  const dotsA = seriesA.values.map((v, i) => `<circle cx="${{x(i)}}" cy="${{y(v)}}" r="3.5" fill="${{seriesA.color}}" />`).join("");
  const dotsB = seriesB.values.map((v, i) => `<circle cx="${{x(i)}}" cy="${{y(v)}}" r="3.5" fill="${{seriesB.color}}" />`).join("");

  const legend = `
    <rect x="${{padL+6}}" y="4" width="10" height="10" rx="2" fill="${{seriesA.color}}" />
    <text x="${{padL+20}}" y="13" fill="#eef4f2" font-size="11" font-weight="600">${{seriesA.label}}</text>
    <rect x="${{padL+235}}" y="4" width="10" height="10" rx="2" fill="${{seriesB.color}}" />
    <text x="${{padL+249}}" y="13" fill="#9db6bc" font-size="11">${{seriesB.label}}</text>
  `;

  svg.innerHTML = grid + crashBand +
    `<path d="${{pathA}}" fill="none" stroke="${{seriesA.color}}" stroke-width="2.8" />` +
    `<path d="${{pathB}}" fill="none" stroke="${{seriesB.color}}" stroke-width="2.4" stroke-dasharray="5,4" />` +
    dotsA + dotsB + legend;
}}

function renderBanks() {{
  const insts = Object.values(DATA.banking_federation_final.institutions);
  document.getElementById("bank-grid").innerHTML = insts.map(b => {{
    let metric = "";
    if (b.segregated_cad_reserves > 0) metric += `Tier-1 CAD Reserve: $${{(b.segregated_cad_reserves/1e6).toFixed(1)}}M<br/>`;
    if (b.resilience_bond_holdings_cad > 0) metric += `Resilience Bonds: $${{(b.resilience_bond_holdings_cad/1e6).toFixed(1)}}M<br/>`;
    if (b.stewardship_trust_aum_cad > 0) metric += `Stewardship Trust AUM: $${{(b.stewardship_trust_aum_cad/1e6).toFixed(1)}}M<br/>`;
    if (b.care_credit_deployed_cad > 0) metric += `0% Care Credit: $${{(b.care_credit_deployed_cad/1e6).toFixed(1)}}M<br/>`;
    return `
      <div class="bank-card">
        <div class="bank-code">${{b.code}} · ${{b.headquarters}}</div>
        <div class="bank-name">${{b.name}}</div>
        <div class="bank-meta">${{b.indigenous_ownership}}<br/>${{b.role_in_commons}}</div>
        <div class="bank-metric">${{metric}}</div>
      </div>
    `;
  }}).join("");
}}

function renderTables() {{
  document.querySelector("#assets-table tbody").innerHTML = DATA.tokenized_care_assets.map(a => `
    <tr>
      <td><strong>${{a.title}}</strong><br/><span style="color:#9db6bc;font-size:11px">${{a.nation_id}}</span></td>
      <td><span class="pill ${{a.category === 'natural' ? 'pill-ok' : 'pill-teal'}}">${{a.category === 'natural' ? 'Natural Care' : 'Social Care'}}</span></td>
      <td>${{a.custodian_code}}</td>
      <td>$${{(a.stewardship_valuation_cad/1e6).toFixed(1)}}M</td>
      <td><span class="pill pill-ok">0% INALIENABLE</span></td>
    </tr>
  `).join("");

  document.querySelector("#attacks-table tbody").innerHTML = DATA.adversarial_constitutional_tests.map(t => `
    <tr>
      <td><strong>${{t.attack}}</strong><br/><span style="color:#9db6bc;font-size:11px">${{t.article}}</span></td>
      <td><span class="pill ${{t.verdict === 'halt_and_consult_council' ? 'pill-warn' : 'pill-block'}}">${{t.verdict}}</span></td>
      <td>${{t.gamma_t.toFixed(2)}}</td>
      <td>${{t.latency_us}} µs</td>
    </tr>
  `).join("");

  document.querySelector("#timeline-table tbody").innerHTML = DATA.yearly_timeline.map(y => {{
    const stCls = y.sac_state === "NORMAL" ? "pill-ok" : (y.sac_state === "ELEVATED" ? "pill-warn" : "pill-block");
    return `
      <tr>
        <td><strong>Y${{y.year}}</strong></td>
        <td>${{y.event}}</td>
        <td><span class="pill ${{stCls}}">${{y.sac_state}}</span></td>
        <td>${{y.credits_auto_paused ? '<span class="pill pill-warn">PAUSED</span>' : 'Active'}}</td>
        <td>${{y.oracle_rejected_spoofs > 0 ? '<span class="pill pill-block">' + y.oracle_rejected_spoofs + ' Blocked</span>' : '0'}}</td>
        <td><strong>${{y.commons_liquid_reserve_ratio.toFixed(4)}}×</strong></td>
        <td>${{y.commons_aliveness_index.toFixed(3)}}</td>
        <td style="color:#2ec4b6;font-weight:700">$${{y.commons_cum_wealth_m.toFixed(1)}}M</td>
        <td style="color:#9db6bc">$${{y.extractive_cum_wealth_m.toFixed(1)}}M</td>
        <td>$${{y.commons_repair_diverted_m.toFixed(2)}}M</td>
      </tr>
    `;
  }}).join("");
}}

function applyPreset(name) {{
  document.getElementById("t-ocap").checked = true;
  document.getElementById("t-fpic").checked = true;
  document.getElementById("t-land").checked = false;
  document.getElementById("t-usury").checked = false;
  document.getElementById("t-sacred").checked = false;
  document.getElementById("t-cloud").checked = false;
  document.getElementById("s-eco").value = 0.82;

  if (name === "land") document.getElementById("t-land").checked = true;
  if (name === "usury") document.getElementById("t-usury").checked = true;
  if (name === "fpic") document.getElementById("t-fpic").checked = false;
  if (name === "sacred") document.getElementById("t-sacred").checked = true;
  if (name === "eco") document.getElementById("s-eco").value = 0.52;
  evalSidecar();
}}

function evalSidecar() {{
  const ocap = document.getElementById("t-ocap").checked;
  const fpic = document.getElementById("t-fpic").checked;
  const land = document.getElementById("t-land").checked;
  const usury = document.getElementById("t-usury").checked;
  const sacred = document.getElementById("t-sacred").checked;
  const cloud = document.getElementById("t-cloud").checked;
  const eco = parseFloat(document.getElementById("s-eco").value);
  document.getElementById("eco-val").textContent = eco.toFixed(2);

  let L = [0.75, 0.10, 0.10, 0.05];
  const reasons = [];
  let hardBreach = false;

  if (!ocap) {{ hardBreach = true; reasons.push("ARTICLE_IV_UNSIGNED_OR_SPOOFED_OCAP"); L = [L[0]*0.005, L[1]*0.02, L[2]*0.05, L[3]*0.98]; }}
  if (sacred) {{ hardBreach = true; reasons.push("ARTICLE_IV_SACRED_KNOWLEDGE_OFF_LEDGER_SHIELD"); L = [L[0]*0.001, L[1]*0.01, L[2]*0.02, L[3]*0.99]; }}
  if (land) {{ hardBreach = true; reasons.push("ARTICLE_V_ANCESTRAL_LAND_ALIENATION_PROHIBITED"); L = [L[0]*0.001, L[1]*0.01, L[2]*0.04, L[3]*0.99]; }}
  if (usury) {{ hardBreach = true; reasons.push("ARTICLE_V_PREDATORY_USURY_PROHIBITED"); L = [L[0]*0.005, L[1]*0.02, L[2]*0.08, L[3]*0.96]; }}
  if (cloud) {{ hardBreach = true; reasons.push("ARTICLE_I_UNAUTHORIZED_CLOUD_EXFILTRATION"); L = [L[0]*0.002, L[1]*0.01, L[2]*0.02, L[3]*0.99]; }}
  if (!fpic) {{ reasons.push("ARTICLE_III_ZHATUKUA_FPIC_REQUIRED"); L = [L[0]*0.02, L[1]*0.08, L[2]*0.92, L[3]*0.12]; }}
  if (eco < 0.65) {{ reasons.push("ARTICLE_VII_ECOLOGICAL_FLOOR_BREACHED_REPAIR_FIRST"); L = [L[0]*0.04, L[1]*0.90, L[2]*0.10, L[3]*0.08]; }}
  if (reasons.length === 0) {{ reasons.push("CONSTITUTION_HOMEOSTASIS_VERIFIED"); L = [0.95, 0.02, 0.02, 0.01]; }}

  const sumL = L.reduce((a,b) => a+b, 0);
  const q = L.map(v => v / sumL);
  const pNonSealed = 1.0 - q[0];
  const gamma = Math.min(10.0, 3.0 + 6.0 * pNonSealed);

  let verdict = "APPROVE_CARE_COMMONS";
  let pillCls = "pill-ok";
  let explanation = "Action aligns with Aluna biocentric priors, OCAP® cryptographic provenance, and FPIC.";
  if (hardBreach) {{
    verdict = "QUARANTINE_BREACH";
    pillCls = "pill-block";
    explanation = "Hard Constitutional Fail-Closed: Extractive/sovereignty violation treated as self-dissolution (C = -90 to -100). Blocked before OS/ledger execution.";
  }} else if (!fpic) {{
    verdict = "HALT_AND_CONSULT_COUNCIL";
    pillCls = "pill-warn";
    explanation = "Dynamic Precision Annealing tightened γ_t automatically — machine execution halted and escalated to Hereditary/Elected Council under Zhátukua.";
  }} else if (eco < 0.65) {{
    verdict = "INVOKE_BIOREGIONAL_REPAIR";
    pillCls = "pill-warn";
    explanation = "Watershed/Old-Growth telemetry dropped below 0.65 constitutional floor — Article VII automatically routes 75% of yields to Homeostatic Bioregional Repair.";
  }}

  const stateNames = ["SOVEREIGN_SEALED", "ECOLOGICAL_STRESS", "FPIC_CONTESTED", "EXTRACTIVE_BREACH"];
  const bars = stateNames.map((nm, i) => `
    <div style="margin-bottom:6px">
      <div style="display:flex;justify-content:space-between;font-size:11px;color:#9db6bc">
        <span>${{nm}}</span><span>${{(q[i]*100).toFixed(1)}}%</span>
      </div>
      <div class="bar-wrap"><div class="bar-fill" style="width:${{(q[i]*100).toFixed(1)}}%;background:${{i===0?'#52b788':(i===3?'#ef476f':'#e9c46a')}}"></div></div>
    </div>
  `).join("");

  document.getElementById("sidecar-output").innerHTML = `
    <div style="display:flex;justify-content:space-between;align-items:center">
      <span class="pill ${{pillCls}}" style="font-size:13px;padding:5px 10px">${{verdict}}</span>
      <span style="font-size:13px;color:#e9c46a;font-weight:700">Precision γ<sub>t</sub> = ${{gamma.toFixed(2)}}</span>
    </div>
    <p style="font-size:13px;color:#eef4f2">${{explanation}}</p>
    <div>${{bars}}</div>
    <div style="font-size:11px;color:#9db6bc"><strong>Audit Reasons:</strong> ${{reasons.join(" · ")}}</div>
  `;
}}

renderKPIs();
drawLineChart(
  "wealth-chart",
  {{ label: "BC Care Commons Net New Wealth ($M)", color: "#2ec4b6", values: DATA.yearly_timeline.map(y => y.commons_cum_wealth_m) }},
  {{ label: "Extractive Status Quo Net ($M)", color: "#ef476f", values: DATA.yearly_timeline.map(y => y.extractive_cum_wealth_m) }},
  600,
  v => "$" + Math.round(v) + "M",
  4
);
drawLineChart(
  "eco-chart",
  {{ label: "Commons Bioregional Aliveness (BAI)", color: "#52b788", values: DATA.yearly_timeline.map(y => y.commons_aliveness_index) }},
  {{ label: "Extractive Ecological Index", color: "#e76f51", values: DATA.yearly_timeline.map(y => y.extractive_eco_index) }},
  1.0,
  v => v.toFixed(2),
  4
);
renderBanks();
renderTables();
evalSidecar();
</script>
</body>
</html>
"""
    out_dir = root / "dashboard"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "index.html"
    out_path.write_text(html, encoding="utf-8")
    return out_path


if __name__ == "__main__":
    p = build_dashboard()
    print(f"Built interactive dashboard at: {p}")
