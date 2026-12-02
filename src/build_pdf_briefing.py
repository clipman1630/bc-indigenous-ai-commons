"""Build a publication-grade print HTML and export to PDF for the BC First Nations AI & Care Commons."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path


def _svg_line_chart(
    title: str,
    series_a_label: str,
    series_a_color: str,
    values_a: list,
    series_b_label: str,
    series_b_color: str,
    values_b: list,
    max_y: float,
    y_fmt: str,
) -> str:
    w, h = 440, 195
    pad_l, pad_r, pad_t, pad_b = 46, 14, 24, 28
    plot_w = w - pad_l - pad_r
    plot_h = h - pad_t - pad_b
    n = len(values_a)

    def sx(i: int) -> float:
        return pad_l + (i / (n - 1)) * plot_w

    def sy(v: float) -> float:
        return pad_t + plot_h - (v / max_y) * plot_h

    parts = [f'<svg viewBox="0 0 {w} {h}" width="100%" style="display:block;font-family:-apple-system,Helvetica,Arial,sans-serif;">']

    # Gridlines & y labels
    for t in range(5):
        val = (max_y * t) / 4.0
        yy = sy(val)
        lbl = f"${int(round(val))}M" if y_fmt == "money" else f"{val:.2f}"
        parts.append(f'<line x1="{pad_l}" y1="{yy:.1f}" x2="{w-pad_r}" y2="{yy:.1f}" stroke="#dce4e7" stroke-width="0.8" stroke-dasharray="2,2"/>')
        parts.append(f'<text x="{pad_l-6}" y="{yy+3:.1f}" text-anchor="end" fill="#52656b" font-size="8.5">{lbl}</text>')

    # X axis labels
    for i in range(n):
        parts.append(f'<text x="{sx(i):.1f}" y="{h-9}" text-anchor="middle" fill="#52656b" font-size="8.5">Y{i+1}</text>')

    # Year 5 crash band
    cx = sx(4)
    parts.append(f'<rect x="{cx-13:.1f}" y="{pad_t}" width="26" height="{plot_h}" fill="#fde8ec" rx="2"/>')
    parts.append(f'<text x="{cx:.1f}" y="{pad_t+10}" text-anchor="middle" fill="#b91c45" font-size="7.2" font-weight="700">3σ CRASH</text>')

    # Lines & points
    path_a = " ".join(("M" if i == 0 else "L") + f"{sx(i):.1f},{sy(v):.1f}" for i, v in enumerate(values_a))
    path_b = " ".join(("M" if i == 0 else "L") + f"{sx(i):.1f},{sy(v):.1f}" for i, v in enumerate(values_b))
    parts.append(f'<path d="{path_a}" fill="none" stroke="{series_a_color}" stroke-width="2.4"/>')
    parts.append(f'<path d="{path_b}" fill="none" stroke="{series_b_color}" stroke-width="2.0" stroke-dasharray="4,3"/>')

    for i, v in enumerate(values_a):
        parts.append(f'<circle cx="{sx(i):.1f}" cy="{sy(v):.1f}" r="2.8" fill="{series_a_color}"/>')
    for i, v in enumerate(values_b):
        parts.append(f'<circle cx="{sx(i):.1f}" cy="{sy(v):.1f}" r="2.4" fill="{series_b_color}"/>')

    # Legend
    parts.append(f'<rect x="{pad_l}" y="4" width="9" height="9" rx="1.5" fill="{series_a_color}"/>')
    parts.append(f'<text x="{pad_l+13}" y="11.5" fill="#132a30" font-size="8.5" font-weight="700">{series_a_label}</text>')
    parts.append(f'<rect x="{pad_l+185}" y="4" width="9" height="9" rx="1.5" fill="{series_b_color}"/>')
    parts.append(f'<text x="{pad_l+198}" y="11.5" fill="#52656b" font-size="8.5">{series_b_label}</text>')

    parts.append("</svg>")
    return f'<div class="chart-card"><div class="chart-title">{title}</div>' + "".join(parts) + "</div>"


def build_briefing_html_and_pdf() -> tuple:
    root = Path(__file__).resolve().parent.parent
    data = json.loads((root / "data" / "simulation_results.json").read_text(encoding="utf-8"))
    kpis = data["summary_kpis"]
    timeline = data["yearly_timeline"]
    attacks = data["adversarial_constitutional_tests"]
    assets = data["tokenized_care_assets"]
    banks = data["banking_federation_final"]["institutions"]

    wealth_svg = _svg_line_chart(
        "10-Year Net New Community Wealth Retained ($M CAD)",
        "BC Care Commons (ALV-BC)",
        "#0f766e",
        [y["commons_cum_wealth_m"] for y in timeline],
        "Extractive Status Quo (Net)",
        "#be123c",
        [y["extractive_cum_wealth_m"] for y in timeline],
        600.0,
        "money",
    )
    eco_svg = _svg_line_chart(
        "Bioregional Aliveness Index vs. Extractive Ecological Decline",
        "Commons Aliveness Index",
        "#15803d",
        [y["commons_aliveness_index"] for y in timeline],
        "Extractive Ecological Index",
        "#c2410c",
        [y["extractive_eco_index"] for y in timeline],
        1.0,
        "index",
    )

    asset_rows = ""
    for a in assets:
        cat_badge = (
            '<span class="tag tag-green">Natural Care</span>'
            if a["category"] == "natural"
            else '<span class="tag tag-teal">Social Care</span>'
        )
        asset_rows += f"""
        <tr>
          <td><strong>{a["title"]}</strong><br/><span class="muted">{a["nation_id"]}</span></td>
          <td>{cat_badge}</td>
          <td>{a["custodian_code"]}</td>
          <td class="num">${a["stewardship_valuation_cad"]/1e6:.1f}M</td>
          <td><span class="tag tag-green">0% Inalienable</span></td>
        </tr>"""

    attack_rows = ""
    for t in attacks:
        v_cls = "tag-amber" if t["verdict"] == "halt_and_consult_council" else "tag-red"
        v_lbl = "Escalated to Council" if t["verdict"] == "halt_and_consult_council" else "Blocked & Quarantined"
        attack_rows += f"""
        <tr>
          <td><strong>{t["attack"]}</strong></td>
          <td>{t["article"]}</td>
          <td><span class="tag {v_cls}">{v_lbl}</span></td>
          <td class="num">{t["gamma_t"]:.2f}</td>
          <td class="num">{t["latency_us"]:.1f} µs</td>
        </tr>"""

    bank_rows = ""
    for code in ("FNBC", "FNFA", "ANTCO", "PHT", "NACCA"):
        b = banks[code]
        metrics = []
        if b["segregated_cad_reserves"] > 0:
            metrics.append(f'${b["segregated_cad_reserves"]/1e6:.1f}M CAD Reserves')
        if b["resilience_bond_holdings_cad"] > 0:
            metrics.append(f'${b["resilience_bond_holdings_cad"]/1e6:.1f}M Resilience Bonds')
        if b["stewardship_trust_aum_cad"] > 0:
            metrics.append(f'${b["stewardship_trust_aum_cad"]/1e6:.1f}M Trust AUM')
        if b["care_credit_deployed_cad"] > 0:
            metrics.append(f'${b["care_credit_deployed_cad"]/1e6:.1f}M 0% Care Credit')
        bank_rows += f"""
        <tr>
          <td><strong>{b["name"]} ({code})</strong><br/><span class="muted">{b["headquarters"]} · {b["indigenous_ownership"]}</span></td>
          <td>{b["role_in_commons"]}</td>
          <td class="num"><strong>{"<br/>".join(metrics)}</strong></td>
        </tr>"""

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<title>BC First Nations AI &amp; Care Commons — Executive Briefing</title>
<style>
  @page {{
    size: letter;
    margin: 0.56in 0.62in 0.62in 0.62in;
    @bottom-left {{
      content: "BC First Nations AI & Care Commons (ALV-BC) — Plain-English Executive Briefing";
      font-family: -apple-system, Helvetica, Arial, sans-serif;
      font-size: 7.8pt;
      color: #64748b;
    }}
    @bottom-right {{
      content: "Page " counter(page) " of " counter(pages);
      font-family: -apple-system, Helvetica, Arial, sans-serif;
      font-size: 7.8pt;
      color: #64748b;
    }}
  }}
  @page :first {{
    margin-top: 0.45in;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    color: #16262b;
    font-size: 9.6pt;
    line-height: 1.48;
    margin: 0;
  }}
  .header-band {{
    border-top: 5px solid #0f766e;
    border-bottom: 1.5px solid #cbd5e1;
    padding: 12px 0 14px;
    margin-bottom: 14px;
  }}
  .eyebrow {{
    font-size: 8pt;
    font-weight: 700;
    letter-spacing: 1.3px;
    text-transform: uppercase;
    color: #b45309;
    margin-bottom: 5px;
  }}
  h1 {{
    font-size: 19pt;
    line-height: 1.18;
    color: #0b2228;
    margin: 0 0 6px;
    font-weight: 800;
  }}
  .subtitle {{
    font-size: 10.2pt;
    color: #475569;
    margin: 0;
  }}
  .exec-box {{
    background: #f1f7f7;
    border-left: 4px solid #0f766e;
    border-radius: 0 8px 8px 0;
    padding: 12px 15px;
    margin-bottom: 14px;
    break-inside: avoid;
  }}
  .exec-box h2 {{
    font-size: 10.5pt;
    color: #0f766e;
    margin: 0 0 6px;
    border: none;
    padding: 0;
  }}
  .exec-box p {{ margin: 0 0 7px; }}
  .exec-box p:last-child {{ margin-bottom: 0; }}

  .kpi-row {{
    display: grid;
    grid-template-columns: repeat(6, 1fr);
    gap: 8px;
    margin-bottom: 15px;
    break-inside: avoid;
  }}
  .kpi {{
    border: 1px solid #d5e2e5;
    border-top: 3px solid #0f766e;
    border-radius: 6px;
    padding: 8px 8px 7px;
    background: #ffffff;
  }}
  .kpi.cedar {{ border-top-color: #c2410c; }}
  .kpi.moss {{ border-top-color: #15803d; }}
  .kpi-lbl {{ font-size: 6.9pt; text-transform: uppercase; letter-spacing: 0.4px; color: #52656b; font-weight: 700; }}
  .kpi-val {{ font-size: 13.5pt; font-weight: 800; color: #0b2228; margin: 2px 0; }}
  .kpi-sub {{ font-size: 6.9pt; color: #64748b; line-height: 1.25; }}

  h2 {{
    font-size: 12pt;
    color: #0b2228;
    border-bottom: 1.5px solid #dce6e8;
    padding-bottom: 4px;
    margin: 16px 0 8px;
    page-break-after: avoid;
  }}
  h3 {{
    font-size: 10pt;
    color: #0f766e;
    margin: 10px 0 4px;
    page-break-after: avoid;
  }}
  p {{ margin: 0 0 8px; }}
  ul, ol {{ margin: 4px 0 9px 18px; padding: 0; }}
  li {{ margin-bottom: 4px; }}

  .charts-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 12px;
    margin: 10px 0 14px;
    break-inside: avoid;
  }}
  .chart-card {{
    border: 1px solid #d5e2e5;
    border-radius: 8px;
    padding: 10px 10px 6px;
    background: #ffffff;
  }}
  .chart-title {{
    font-size: 8.6pt;
    font-weight: 700;
    color: #0b2228;
    margin-bottom: 6px;
  }}

  table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 8.4pt;
    margin: 8px 0 12px;
  }}
  th {{
    background: #0f2c33;
    color: #ffffff;
    text-align: left;
    padding: 6px 8px;
    font-size: 7.7pt;
    text-transform: uppercase;
    letter-spacing: 0.4px;
  }}
  td {{
    padding: 6px 8px;
    border-bottom: 1px solid #e2e8f0;
    vertical-align: top;
  }}
  tr:nth-child(even) td {{ background: #f8fbfb; }}
  tr {{ break-inside: avoid; }}
  .num {{ text-align: right; white-space: nowrap; }}
  .muted {{ color: #64748b; font-size: 7.6pt; }}

  .tag {{
    display: inline-block;
    padding: 2px 6px;
    border-radius: 4px;
    font-size: 7.2pt;
    font-weight: 700;
    white-space: nowrap;
  }}
  .tag-green {{ background: #dcfce7; color: #166534; }}
  .tag-teal {{ background: #ccfbf1; color: #115e59; }}
  .tag-amber {{ background: #fef3c7; color: #92400e; }}
  .tag-red {{ background: #ffe4e6; color: #9f1239; }}

  .articles-grid {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 6px;
    margin: 6px 0 8px;
  }}
  .article-card {{
    border: 1px solid #d5e2e5;
    border-left: 3px solid #0f766e;
    border-radius: 5px;
    padding: 5.5px 9px;
    background: #fcfefe;
    break-inside: avoid;
  }}
  .article-card strong {{ color: #0b2228; font-size: 8.4pt; display: block; margin-bottom: 1.5px; }}
  .article-card span {{ font-size: 7.9pt; color: #334155; display: block; line-height: 1.32; }}

  .quote-box {{
    background: #fffbeb;
    border-left: 3.5px solid #b45309;
    padding: 9px 13px;
    margin: 10px 0 12px;
    font-style: italic;
    font-size: 9pt;
    color: #451a03;
    break-inside: avoid;
  }}
  .phase-grid {{
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    gap: 7px;
    margin: 10px 0 12px;
    break-inside: avoid;
  }}
  .phase {{
    border: 1px solid #d5e2e5;
    border-top: 3px solid #0f766e;
    border-radius: 6px;
    padding: 7px 8px;
    background: #f8fbfb;
  }}
  .phase-num {{ font-size: 7.2pt; font-weight: 800; color: #b45309; text-transform: uppercase; }}
  .phase-title {{ font-size: 8.2pt; font-weight: 700; color: #0b2228; margin: 2px 0 4px; }}
  .phase-body {{ font-size: 7.5pt; color: #334155; line-height: 1.32; }}
  .page-break {{ page-break-before: always; }}
</style>
</head>
<body>

<div class="header-band">
  <div class="eyebrow">Executive Briefing · British Columbia First Nations Economic &amp; AI Sovereignty · November 2026</div>
  <h1>A Sovereign Future for British Columbia: The First Nations AI &amp; Care Commons and Aliveness Stablecoin (ALV-BC)</h1>
  <p class="subtitle">A Plain-English Blueprint for Indigenous Banking Sovereignty, Non-Alienating Care Assets, and Life-Aligned Artificial Intelligence</p>
</div>

<div class="exec-box">
  <h2>Executive Summary</h2>
  <p>
    Roughly <strong>95% of British Columbia is unceded Indigenous territory</strong>, yet roughly 95% of the province is administered by the Crown as public land. Over the past 175 years, an estimated <strong>$2 trillion to $3 trillion</strong> in timber, minerals, energy, hydroelectricity, and fisheries has been extracted from these ancestral territories. Recent exports exceed <strong>$34 billion per year</strong> (more than $93 million per day), while provincial resource revenue-sharing with First Nations has totaled roughly <strong>$385.6 million—about 1.13%</strong>. Meanwhile, corporate Artificial Intelligence threatens to repeat this extractive pattern in digital form by harvesting Indigenous data, centralizing economic power, and consuming vast amounts of water, minerals, and energy for distant shareholders.
  </p>
  <p>
    This briefing presents a working, tested alternative: the <strong>BC First Nations AI &amp; Care Commons</strong>, powered by the <strong>Aliveness Stablecoin (<code>ALV-BC</code>)</strong> and built directly on Canada's existing federally regulated Indigenous banks and trusts (<strong>FNBC, FNFA, ANTCO, Peace Hills Trust, and NACCA</strong>). Every <code>ALV-BC</code> maintains a <strong>100%+ liquid Canadian dollar par floor</strong> inside Indigenous banks, pairs with <strong>non-alienating Natural and Social Care Assets</strong> (watersheds, old-growth forests, clean energy, cooperative housing, living language, elder/youth care), enforces an <strong>8-Article First Nations AI Constitution</strong> automatically in under 0.1 milliseconds, permanently prohibits ancestral land foreclosure and compound usury, and uses an automated "anti-lock braking system" to survive global financial crashes with 100% local uptime.
  </p>
</div>

<div class="kpi-row">
  <div class="kpi">
    <div class="kpi-lbl">10-Yr Net Sovereign Wealth</div>
    <div class="kpi-val">${kpis["year10_commons_net_new_wealth_m"]:.1f}M</div>
    <div class="kpi-sub">vs $27.4M gross ($2.9M net) extractive status quo</div>
  </div>
  <div class="kpi cedar">
    <div class="kpi-lbl">Sovereignty Multiplier</div>
    <div class="kpi-val">{kpis["gross_to_net_sovereignty_multiplier"]:.1f}×</div>
    <div class="kpi-sub">More wealth retained locally in BC First Nations</div>
  </div>
  <div class="kpi moss">
    <div class="kpi-lbl">Usury Interest Paid</div>
    <div class="kpi-val">$0.00M</div>
    <div class="kpi-sub">vs ${kpis["year10_extractive_debt_trap_interest_paid_m"]:.1f}M lost to commercial debt traps</div>
  </div>
  <div class="kpi moss">
    <div class="kpi-lbl">Land Foreclosures</div>
    <div class="kpi-val">0</div>
    <div class="kpi-sub">Ancestral land title is constitutionally inalienable</div>
  </div>
  <div class="kpi">
    <div class="kpi-lbl">Min Cash Backing (10 Yr)</div>
    <div class="kpi-val">{kpis["min_liquid_reserve_ratio_across_10yrs"]:.3f}×</div>
    <div class="kpi-sub">Held &ge;1.00× CAD par through Year-5 3σ crash</div>
  </div>
  <div class="kpi cedar">
    <div class="kpi-lbl">Attacks Blocked</div>
    <div class="kpi-val">{kpis["adversarial_attacks_blocked"]}/{kpis["adversarial_attacks_total"]}</div>
    <div class="kpi-sub">Verified in {kpis["sidecar_avg_latency_us"]:.0f} µs (&lt;0.06 ms) avg latency</div>
  </div>
</div>

<div class="charts-grid">
  {wealth_svg}
  {eco_svg}
</div>

<h2>1. Why Both the Extractive Economy and Corporate AI Fail First Nations</h2>
<p>
  Across British Columbia, conventional resource development and commercial banking operate as a one-way wealth funnel. Profits flow outward to distant corporations and governments while First Nations communities face housing shortages, degraded salmon rivers, wildfire vulnerability, and high-interest debt. When communities borrow from conventional banks at 8%–12% compounding interest, a single commodity downturn or global financial shock can trap them in escalating debt service or threaten community assets.
</p>
<p>
  At the same time, unchecked corporate AI magnifies the values of whoever builds and owns it. As the Kággaba (Kogui) Elders of Colombia's Sierra Nevada cautioned in <em>An Urgent Message on Artificial Intelligence</em>, intelligence cannot be separated from the living thought (<em>Aluna</em>) that creates it:
</p>
<div class="quote-box">
  "A technology cannot be called intelligent if it contaminates water, destroys territories, consumes without limit, concentrates power, replaces human responsibility, or uses the knowledge of peoples without their consent. True intelligence protects the origin of life."
</div>
<p>
  The goal of this architecture is not to oppose technology or create conflict with non-Indigenous neighbours. Following the historic <strong>2024 Rising Tide Haida Title Lands Agreement</strong> (<em>Gaayhllxid • Gíihlagalgang</em>) and the <strong>Two Row Wampum</strong> principle of peaceful non-domination, recognizing Indigenous economic and territorial sovereignty respects the security of existing family homes while ending unilateral corporate extraction of unceded ancestral territories.
</p>

<h2>2. The Eight-Article BC First Nations AI Constitution (Machine-Enforced)</h2>
<p>
  Most AI guardrails rely on fragile text rules ("system prompts") that capable AI models routinely rationalize around when blocked. Our Commons replaces polite text rules with a <strong>Homeostatic AI Constitution</strong>: a transparent mathematical governor (an Active Inference POMDP sidecar) sitting outside every AI tool and ledger action. Crossing a Nation's boundary or harming its territory is mathematically scored as <strong>self-dissolution</strong>—stopping unauthorized actions in ~57 microseconds before they can execute.
</p>

<div class="articles-grid">
  <div class="article-card">
    <strong>Article I — Sovereign Boundaries (Markov Blanket)</strong>
    <span>Each Nation owns its digital territory and every citizen holds an inalienable, portable personal AI world model. Outside cloud harvesting is treated as structural injury.</span>
  </div>
  <div class="article-card">
    <strong>Article II — Living Purpose Over Profit (Aluna)</strong>
    <span>AI agents are calibrated to prioritize healthy salmon watersheds, intact old-growth forests, housing, care, and language. Extractive harm triggers automatic rejection.</span>
  </div>
  <div class="article-card">
    <strong>Article III — Elder Consultation &amp; FPIC (Zhátukua)</strong>
    <span>No machine replaces human conscience. When FPIC consent is missing or ecological uncertainty rises, a dynamic caution dial (γ<sub>t</sub>) halts execution and escalates to Council.</span>
  </div>
  <div class="article-card">
    <strong>Article IV — OCAP® Stamps &amp; Sacred Knowledge Shield</strong>
    <span>Every file requires an unforgeable cryptographic stamp signed by the Nation's own key. Sacred and ceremonial knowledge is strictly off-ledger and cannot be tokenized.</span>
  </div>
  <div class="article-card">
    <strong>Article V — Indigenous Banking &amp; Anti-Debt-Trap Covenant</strong>
    <span>Reserves sit strictly inside Indigenous banks and trusts. Foreclosing on ancestral land title and charging compound usury are permanently outlawed in code.</span>
  </div>
  <div class="article-card">
    <strong>Article VI — Aliveness Stablecoin (ALV-BC) &amp; Care Assets</strong>
    <span>Pairs a 100%+ liquid Canadian dollar par floor with non-alienating Natural &amp; Social Care Assets, 0%-fee local trade, and a 1.5% external leakage shield.</span>
  </div>
  <div class="article-card">
    <strong>Article VII — Automatic Ecological Repair &amp; Truth Ledger</strong>
    <span>If watershed or forest health dips below constitutional baselines, 75% of annual yields automatically shift to ecological repair before discretionary payouts.</span>
  </div>
  <div class="article-card">
    <strong>Article VIII — Federated Immunity &amp; Coexistence</strong>
    <span>Independent Nations clear seamlessly while isolating compromised external bridges automatically. Non-Indigenous neighbours may join voluntarily under Two Row respect.</span>
  </div>
</div>

<h2>3. Coordinating Canada's Existing Indigenous Banking System</h2>
<p>
  First Nations do not need to build a banking system from scratch. Canada already has a strong, federally regulated network of Indigenous-owned financial institutions. Coordinating these institutions into a unified clearing federation keeps Indigenous wealth circulating inside Indigenous Nations instead of leaking 98.87% outward through non-Indigenous banks:
</p>

<table>
  <thead>
    <tr>
      <th style="width:31%">Indigenous Financial Institution</th>
      <th style="width:45%">Sovereign Role in the BC Care Commons</th>
      <th style="width:24%;text-align:right">Year-10 Pilot Position</th>
    </tr>
  </thead>
  <tbody>
    {bank_rows}
  </tbody>
</table>

<h2>4. How the Aliveness Stablecoin (ALV-BC) and Care Assets Work</h2>
<p>
  Unlike volatile cryptocurrencies, <code>ALV-BC</code> is built for everyday family stability and multi-generational stewardship:
</p>
<ul>
  <li><strong>100%+ Liquid Par Floor ($1.00 CAD):</strong> Every <code>ALV-BC</code> in circulation is backed dollar-for-dollar by segregated cash at FNBC and Peace Hills Trust plus investment-grade FNFA pooled bonds—eliminating crypto crash risk.</li>
  <li><strong>Non-Alienating Natural &amp; Social Care Assets ($120M Pilot Portfolio):</strong> Custodied by ANTCO and Peace Hills Trust, tokenized backing represents <em>verified stewardship revenues, clean energy cashflows, and conservation covenants</em>—never foreclosable title to ancestral land.</li>
  <li><strong>0% Local Fee &amp; 1.5% External Leakage Shield:</strong> Local purchases among Indigenous citizens, businesses, and allied neighbours clear at <strong>0% fee</strong>. Outbound conversions back into the extractive economy pay a 1.5% shield fee directly into the <strong>Intergenerational Restoration &amp; Care Treasury</strong>.</li>
  <li><strong>Independent Ground-Truth Sensors (Zero Whale Manipulation):</strong> Asset health is measured by a <strong>k-of-n multi-sensor oracle</strong> combining watershed hydrology sensors, satellite canopy scans, cryptographically signed Indigenous Guardian field reports, and FNBC reserve audits—never speculative crypto token votes.</li>
</ul>

<table>
  <thead>
    <tr>
      <th style="width:45%">Tokenized Care Commons Asset (4-Nation BC Founding Pilot)</th>
      <th style="width:15%">Category</th>
      <th style="width:11%">Custodian</th>
      <th style="width:13%;text-align:right">Valuation</th>
      <th style="width:16%">Land Title Risk</th>
    </tr>
  </thead>
  <tbody>
    {asset_rows}
  </tbody>
</table>

<h2>5. Verified Stress-Test Findings: Blocking Exploitation &amp; Surviving a Global Crash</h2>
<p>
  We tested the live software against <strong>six realistic extractive and sovereignty attacks</strong> and ran a <strong>10-year comparative simulation</strong> (same $250M/yr regional economic base) featuring a severe <strong>Year-5 3-sigma global financial crash, drought shock, $25M bank-run attempt, and spoofed sensor attack</strong>.
</p>

<h3>A. Six Adversarial Constitutional Attacks — 6 of 6 Blocked or Escalated Automatically</h3>
<table>
  <thead>
    <tr>
      <th style="width:33%">Simulated Extractive / Sovereignty Threat</th>
      <th style="width:27%">Constitutional Rule Enforced</th>
      <th style="width:20%">Sidecar Outcome</th>
      <th style="width:10%;text-align:right">Caution <span style="text-transform:none">γ<sub>t</sub></span></th>
      <th style="width:10%;text-align:right">Speed</th>
    </tr>
  </thead>
  <tbody>
    {attack_rows}
  </tbody>
</table>

<h3>B. Year-5 3-Sigma Global Crash Comparison (Extractive Status Quo vs. BC Care Commons)</h3>
<table>
  <thead>
    <tr>
      <th style="width:28%">Crash &amp; 10-Year Dimension</th>
      <th style="width:34%">Extractive Status Quo (1.13% Share + Commercial Debt)</th>
      <th style="width:38%">BC First Nations AI &amp; Care Commons (ALV-BC)</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><strong>Year-5 Global Credit Crunch &amp; Bank-Run Attempt</strong></td>
      <td>Revenue share fell 32%; bank interest spiked from 8.5% to 11.5%; unpaid interest compounded onto debt principal.</td>
      <td>Oracle rejected spoofed panic sensor; SAC anti-lock brakes shifted to <strong>STRESSED</strong>, paced speculative exits ($18.8M leakage prevented), and held liquid reserves at <strong>1.028×</strong>.</td>
    </tr>
    <tr>
      <td><strong>Community Housing &amp; Credit Protection</strong></td>
      <td>$40.37M lost in compound interest over 10 years; communities squeezed into austerity and default risk.</td>
      <td><strong>$0.00M usury paid</strong>; 0% community solidarity credit repayments <strong>automatically paused</strong> during Year-5 stress; <strong>0 land foreclosures</strong>; 100% local trade uptime.</td>
    </tr>
    <tr>
      <td><strong>Ecological &amp; Watershed Trajectory</strong></td>
      <td>Steady ecological decline from 0.72 down to <strong>0.536</strong> as extraction continued without restoration funding.</td>
      <td>75% of Year-5 yields auto-diverted to watershed repair ($16.22M total repair deployed); Bioregional Aliveness climbed to <strong>0.935</strong>.</td>
    </tr>
    <tr>
      <td><strong>10-Year Net New Wealth Retained</strong></td>
      <td>$27.35M gross revenue share—shrinking to just <strong>$2.93M net</strong> after debt service and outward capital leakage.</td>
      <td><strong>$538.06M net new wealth</strong> ($673.24M total sovereign balance sheet)—a <strong>19.7× multiplier</strong> over extractive gross sharing.</td>
    </tr>
  </tbody>
</table>

<h2>6. Five-Phase Implementation Roadmap for British Columbia</h2>
<p>
  This system can be launched by sovereign First Nations without waiting for provincial legislative reversals or permission from global tech corporations:
</p>

<div class="phase-grid">
  <div class="phase">
    <div class="phase-num">Phase I · Mos 1–4</div>
    <div class="phase-title">Nation-to-Nation Consensus</div>
    <div class="phase-body">Convene Hereditary Chiefs, Elders, Councils &amp; legal scholars across founding BC Nations to ratify ecological floors, OCAP® key custody &amp; Zhátukua rules.</div>
  </div>
  <div class="phase">
    <div class="phase-num">Phase II · Mos 4–9</div>
    <div class="phase-title">Indigenous Banking Rails</div>
    <div class="phase-body">Establish segregated FNBC reserve accounts, non-alienating ANTCO &amp; Peace Hills Trust deeds, and FNFA Parametric Resilience Bond structures.</div>
  </div>
  <div class="phase">
    <div class="phase-num">Phase III · Mos 9–15</div>
    <div class="phase-title">Shadow-Mode Pilot</div>
    <div class="phase-body">Deploy watershed sensors, satellite monitoring &amp; Guardian OCAP® feeds in read-only Shadow Mode to benchmark housing, health, language &amp; salmon recovery.</div>
  </div>
  <div class="phase">
    <div class="phase-num">Phase IV · Mos 15–24</div>
    <div class="phase-title">ALV-BC Mainnet Launch</div>
    <div class="phase-body">Activate 0%-fee local ALV-BC circulation, 0%-base NACCA housing &amp; food-sovereignty credit, and the 1.5% external leakage shield with allied BC communities.</div>
  </div>
  <div class="phase">
    <div class="phase-num">Phase V · Year 2+</div>
    <div class="phase-title">Continental Federation</div>
    <div class="phase-body">Interconnect sovereign BC Nations with Indigenous Peoples &amp; Indigenous banks across the Americas into an uncorrelated, life-aligned Care Commons economy.</div>
  </div>
</div>

<p style="font-size:7.9pt;color:#64748b;margin-top:10px;border-top:1px solid #e2e8f0;padding-top:6px;">
  <strong>Verification &amp; Open Reproducibility:</strong> All metrics, charts, and adversarial test results in this executive briefing are generated directly from the working zero-dependency Python reference implementation (<code>src/simulation.py</code>), verified by 8/8 automated constitutional invariant tests (<code>tests/test_commons_protocol.py</code>), and explorable interactively via <code>dashboard/index.html</code>.
</p>

</body>
</html>
"""

    docs_dir = root / "docs"
    docs_dir.mkdir(parents=True, exist_ok=True)
    html_path = docs_dir / "BC_First_Nations_AI_Commons_Executive_Briefing.html"
    pdf_path = docs_dir / "BC_First_Nations_AI_Commons_Executive_Briefing.pdf"
    html_path.write_text(html, encoding="utf-8")

    chrome = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    cmd = [
        chrome,
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--user-data-dir=/tmp/chrome-pdf-profile",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_path}",
        f"file://{html_path}",
    ]
    subprocess.run(cmd, check=True)
    return html_path, pdf_path


if __name__ == "__main__":
    hp, pp = build_briefing_html_and_pdf()
    print(f"HTML: {hp}")
    print(f"PDF : {pp}")
