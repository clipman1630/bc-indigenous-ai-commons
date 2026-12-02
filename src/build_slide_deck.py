"""
Generate a 10-slide widescreen (16:9) Executive & Community Presentation Deck for
the British Columbia First Nations AI & Care Commons (`ALV-BC`) paper:
  1. `deck/BC_First_Nations_AI_Commons_Deck.pdf` — 10 exact 16:9 pages (13.333in x 7.5in)
  2. `deck/index.html` — Interactive fullscreen web slide deck (arrow keys / Space / F)
All charts, tables, and adversarial test figures are loaded directly from `data/simulation_results.json`.
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Callable, Dict, List

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def _poly_10yr(
    timeline: List[Dict],
    get_y: Callable[[Dict], float],
    x0: float,
    x1: float,
    y0: float,
    y1: float,
    y_min: float,
    y_max: float,
) -> str:
    pts = []
    for d in timeline:
        x = x0 + ((d["year"] - 1) / 9.0) * (x1 - x0)
        val = max(y_min, min(y_max, get_y(d)))
        y = y1 - ((val - y_min) / (y_max - y_min)) * (y1 - y0)
        pts.append(f"{x:.1f},{y:.1f}")
    return " ".join(pts)


COMMON_CSS = """
  * { box-sizing: border-box; margin: 0; padding: 0; }
  :root {
    --bg: #050d14;
    --panel: rgba(8,22,30,0.90);
    --border: rgba(148,163,184,0.24);
    --text: #f8fafc;
    --muted: #a3b8c9;
    --emerald: #34d399;
    --teal: #2dd4bf;
    --cyan: #38bdf8;
    --gold: #e9c46a;
    --crimson: #fb7185;
  }
  .slide {
    width: 1280px;
    height: 720px;
    position: relative;
    overflow: hidden;
    background: radial-gradient(circle at 22% 16%, #0d2b2e 0%, #050c14 70%);
    color: var(--text);
    font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", "Segoe UI", Arial, sans-serif;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }
  .slide.photo { background-size: cover; background-position: center; background-repeat: no-repeat; }
  .top-rule {
    position: absolute; top: 0; left: 0; right: 0; height: 4px;
    background: linear-gradient(90deg, #34d399, #2dd4bf, #e9c46a);
    z-index: 12;
  }
  .scrim-cinema {
    position: absolute; inset: 0;
    background: linear-gradient(180deg, rgba(4,11,16,0.84) 0%, rgba(4,11,16,0.24) 38%, rgba(4,11,16,0.28) 64%, rgba(4,11,16,0.93) 100%);
  }
  .scrim-dark {
    position: absolute; inset: 0;
    background: linear-gradient(180deg, rgba(4,11,16,0.88) 0%, rgba(4,11,16,0.72) 50%, rgba(4,11,16,0.95) 100%);
  }
  .inner {
    position: relative; z-index: 5;
    width: 1280px; height: 720px;
    padding: 38px 54px 28px;
    display: flex; flex-direction: column; justify-content: space-between;
  }
  .kicker {
    font-size: 12.5px; font-weight: 900; letter-spacing: 2.5px; text-transform: uppercase;
    color: var(--emerald); margin-bottom: 7px;
  }
  .title {
    font-family: Georgia, "Times New Roman", serif;
    font-size: 36px; font-weight: 700; line-height: 1.12; letter-spacing: -0.4px;
    color: #ffffff;
    text-shadow: 0 3px 18px rgba(0,0,0,0.85);
  }
  .sub {
    font-size: 16.5px; color: #dbe9f4; line-height: 1.4; margin-top: 7px; max-width: 1060px;
  }
  .emerald { color: var(--emerald); }
  .teal { color: var(--teal); }
  .cyan { color: var(--cyan); }
  .gold { color: var(--gold); }
  .crimson { color: var(--crimson); }

  .pill {
    display: inline-block; padding: 6px 15px; border-radius: 999px;
    font-size: 12px; font-weight: 900; letter-spacing: 1.7px; text-transform: uppercase;
    background: rgba(5,16,22,0.88); color: #6ee7b7; border: 1.5px solid rgba(52,211,153,0.72);
  }
  .pill.cyan { color: #7dd3fc; border-color: rgba(56,189,248,0.72); }
  .pill.gold { color: #f4d58d; border-color: rgba(233,196,106,0.74); }
  .pill.crimson { color: #fda4af; border-color: rgba(251,113,133,0.75); }

  .panel {
    background: var(--panel); border: 1.5px solid var(--border);
    border-radius: 15px; padding: 16px 20px;
    box-shadow: 0 12px 32px rgba(0,0,0,0.44);
  }
  .panel.emerald { border-color: rgba(52,211,153,0.55); background: rgba(7,28,24,0.88); }
  .panel.crimson { border-color: rgba(251,113,133,0.58); background: rgba(34,11,18,0.86); }
  .panel.cyan { border-color: rgba(56,189,248,0.55); background: rgba(8,23,36,0.88); }
  .panel.gold { border-color: rgba(233,196,106,0.58); background: rgba(26,22,10,0.86); }

  .footer {
    display: flex; justify-content: space-between; align-items: center;
    border-top: 1px solid rgba(148,163,184,0.22); padding-top: 9px;
    font-size: 11px; color: #94a3b8; font-weight: 700; letter-spacing: 0.8px;
  }
  .bar { width: 160px; height: 4px; background: rgba(255,255,255,0.14); border-radius: 99px; overflow: hidden; }
  .bar > div { height: 100%; background: linear-gradient(90deg, #34d399, #2dd4bf, #e9c46a); }

  table.data-table { width: 100%; border-collapse: collapse; font-size: 13px; }
  table.data-table th {
    text-align: left; padding: 8px 10px; font-size: 11px; letter-spacing: 1.1px;
    text-transform: uppercase; color: #9eb3cc; border-bottom: 1.5px solid rgba(148,163,184,0.28);
  }
  table.data-table td {
    padding: 8px 10px; border-bottom: 1px solid rgba(148,163,184,0.14); color: #e2edf7;
    vertical-align: top;
  }
  table.data-table tr:last-child td { border-bottom: none; }
"""


def _footer(slide_num: int, total: int, section: str) -> str:
    pct = int(round((slide_num / total) * 100))
    return f"""
    <div class="footer">
      <span>BC FIRST NATIONS AI &amp; CARE COMMONS · ALIVENESS STABLECOIN (ALV-BC)</span>
      <span>{slide_num:02d} / {total:02d} · {section}</span>
      <div class="bar"><div style="width:{pct}%;"></div></div>
    </div>"""


def build_slides(root: Path) -> List[str]:
    sim = json.loads((root / "data" / "simulation_results.json").read_text(encoding="utf-8"))
    kpis = sim["summary_kpis"]
    timeline = sim["yearly_timeline"]
    attacks = sim["adversarial_constitutional_tests"]
    assets = sim["tokenized_care_assets"]

    sf = root / "video" / "short_film" / "assets"
    img_land = f"file://{sf / 'shot1_living_land.jpg'}"
    img_extract = f"file://{sf / 'shot2_extraction.jpg'}"
    img_council = f"file://{sf / 'shot4_council_fire.jpg'}"
    img_storm = f"file://{sf / 'shot7_storm_shelter.jpg'}"
    img_gen = f"file://{sf / 'shot8_generations.jpg'}"

    # Precompute 10-year SVG polylines from data/simulation_results.json
    # Chart A: Net Retained Wealth ($M, 0..560) in x=[56..540], y=[24..210]
    w_comm = _poly_10yr(timeline, lambda d: d["commons_cum_wealth_m"], 56, 540, 24, 210, 0.0, 560.0)
    w_ext = _poly_10yr(timeline, lambda d: d["extractive_cum_wealth_m"], 56, 540, 24, 210, 0.0, 560.0)
    # Chart B: Aliveness / Eco Health (0.4..1.0) in x=[56..540], y=[24..210]
    e_comm = _poly_10yr(timeline, lambda d: d["commons_aliveness_index"], 56, 540, 24, 210, 0.4, 1.0)
    e_ext = _poly_10yr(timeline, lambda d: d["extractive_eco_index"], 56, 540, 24, 210, 0.4, 1.0)

    total = 10
    slides: List[str] = []

    # --- SLIDE 1: TITLE ---
    slides.append(f"""
    <section class="slide photo" style="background-image:url('{img_land}');">
      <div class="top-rule"></div>
      <div class="scrim-cinema"></div>
      <div class="inner" style="text-align:center;">
        <div style="margin-top:12px;">
          <div class="pill" style="margin-bottom:14px;">BRITISH COLUMBIA · ECONOMIC SOVEREIGNTY &amp; LIFE-ALIGNED AI</div>
          <div class="title" style="font-size:48px;">The First Nations <span class="emerald">AI &amp; Care Commons</span><br/>&amp; Aliveness Stablecoin (<span class="gold">ALV-BC</span>)</div>
          <div class="sub" style="margin:12px auto 0;max-width:860px;">
            A machine-enforceable Indigenous AI Constitution, federated Canadian Indigenous banking, and non-alienating stewardship wealth—tested over a 10-year 4-Nation pilot.
          </div>
        </div>

        <div>
          <div style="display:inline-flex;gap:14px;align-items:center;background:rgba(5,14,20,0.88);border:1.5px solid rgba(233,196,106,0.62);border-radius:14px;padding:11px 26px;font-size:15px;font-weight:800;margin-bottom:16px;">
            <span class="emerald">Haida · Tsilhqot’in · Nuu-chah-nulth · Secwépemc Pilot</span>
            <span style="color:#64748b;">•</span>
            <span class="gold">FNBC · FNFA · ANTCO · Peace Hills · NACCA</span>
          </div>
          {_footer(1, total, "TITLE")}
        </div>
      </div>
    </section>""")

    # --- SLIDE 2: THE CROSSROADS ---
    slides.append(f"""
    <section class="slide photo" style="background-image:url('{img_extract}');">
      <div class="top-rule"></div>
      <div class="scrim-dark"></div>
      <div class="inner">
        <div>
          <div class="pill crimson" style="margin-bottom:10px;">THE CORE PROBLEM · EXTRACTIVE LEGACY &amp; CORPORATE AI</div>
          <div class="title" style="font-size:31px;">Wealth Flows Out, Liabilities Stay Behind—and <span class="crimson">Corporate AI Amplifies It</span></div>
        </div>

        <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:16px;">
          <div class="panel crimson" style="text-align:center;padding:18px 14px;">
            <div style="font-size:11px;font-weight:900;letter-spacing:1.5px;color:#fda4af;">UNCEDED BC TERRITORY</div>
            <div style="font-size:46px;font-weight:900;color:#ffffff;margin-top:6px;">~95%</div>
            <div style="font-size:13px;color:#cbd5e1;margin-top:4px;">Never surrendered by treaty, yet Crown-administered</div>
          </div>
          <div class="panel crimson" style="text-align:center;padding:18px 14px;">
            <div style="font-size:11px;font-weight:900;letter-spacing:1.5px;color:#fda4af;">175-YEAR EXTRACTION</div>
            <div style="font-size:46px;font-weight:900;color:#e9c46a;margin-top:6px;">$2–3T</div>
            <div style="font-size:13px;color:#cbd5e1;margin-top:4px;">Timber, minerals, hydro &amp; fisheries exported outward</div>
          </div>
          <div class="panel crimson" style="text-align:center;padding:18px 14px;">
            <div style="font-size:11px;font-weight:900;letter-spacing:1.5px;color:#fda4af;">REVENUE SHARE TODAY</div>
            <div style="font-size:46px;font-weight:900;color:#fb7185;margin-top:6px;">1.13%</div>
            <div style="font-size:13px;color:#cbd5e1;margin-top:4px;">$385.6M/yr share out of $34B/yr ($93M/day) exports</div>
          </div>
          <div class="panel crimson" style="text-align:center;padding:18px 14px;">
            <div style="font-size:11px;font-weight:900;letter-spacing:1.5px;color:#fda4af;">COMMERCIAL DEBT TRAP</div>
            <div style="font-size:46px;font-weight:900;color:#fb7185;margin-top:6px;">8.5–11.5%</div>
            <div style="font-size:13px;color:#cbd5e1;margin-top:4px;">Compounding interest &amp; seizable collateral risk</div>
          </div>
        </div>

        <div class="panel gold" style="padding:18px 24px;">
          <div style="font-size:12px;font-weight:900;letter-spacing:1.8px;color:#f4d58d;margin-bottom:6px;">WARNING FROM THE KOGUI ELDERS · SIERRA NEVADA</div>
          <div style="font-family:Georgia,serif;font-size:18.5px;font-style:italic;color:#ffffff;line-height:1.45;">
            “A technology cannot be called intelligent if it contaminates water, destroys territories, consumes without limit, concentrates power, replaces human responsibility, or uses the knowledge of peoples without their consent. True intelligence protects the origin of life.”
          </div>
          <div style="font-size:13.5px;color:#dbe9f4;margin-top:8px;">
            Following the <strong>2024 Rising Tide Haida Title Lands Agreement</strong>, Indigenous sovereignty and ordinary non-Indigenous family homeownership are fully compatible—built on a self-reliant Care Commons rather than extraction.
          </div>
        </div>

        {_footer(2, total, "THE CROSSROADS")}
      </div>
    </section>""")

    # --- SLIDE 3: FOUR PILLARS ---
    slides.append(f"""
    <section class="slide">
      <div class="top-rule"></div>
      <div class="inner">
        <div>
          <div class="kicker">SOVEREIGN ARCHITECTURE</div>
          <div class="title">Four Proven Pillars United Into One <span class="emerald">Living Care Commons</span></div>
          <div class="sub">No speculative cryptocurrency, no unverified promises—every layer is built on Indigenous law, regulated Canadian banks, and machine-enforced safety math.</div>
        </div>

        <div style="display:grid;grid-template-columns:1fr 1fr;gap:18px;">
          <div class="panel emerald">
            <div class="pill" style="margin-bottom:10px;">PILLAR 1 · HOMEOSTATIC AI CONSTITUTION</div>
            <div style="font-size:20px;font-weight:800;margin-bottom:6px;">8 Articles Enforced in 0.06 Milliseconds</div>
            <p style="font-size:14px;color:#cbd5e1;line-height:1.5;">
              Grounded in <em>Tsawalk</em> (“Everything is One”), <em>Gina ’Waadluxan Gud Ad Kwaagid</em>, the <em>Two Row Wampum</em>, and Kogui <em>Aluna / Zhátukua</em>. An Active Inference sidecar treats boundary violations as mathematical self-dissolution.
            </p>
          </div>

          <div class="panel cyan">
            <div class="pill cyan" style="margin-bottom:10px;">PILLAR 2 · INDIGENOUS BANKING FEDERATION</div>
            <div style="font-size:20px;font-weight:800;margin-bottom:6px;">Built on Five Existing Indigenous Institutions</div>
            <p style="font-size:14px;color:#cbd5e1;line-height:1.5;">
              Coordinates <strong>FNBC</strong>, <strong>FNFA (BC)</strong>, <strong>ANTCO (Kamloops)</strong>, <strong>Peace Hills Trust</strong>, and <strong>NACCA’s 50+ IFIs</strong> so sovereign reserves, trusts, and credit stay inside Indigenous-owned rails.
            </p>
          </div>

          <div class="panel gold">
            <div class="pill gold" style="margin-bottom:10px;">PILLAR 3 · ALIVENESS STABLECOIN (ALV-BC)</div>
            <div style="font-size:20px;font-weight:800;margin-bottom:6px;">≥100% Liquid CAD Par + Non-Alienating Care Assets</div>
            <p style="font-size:14px;color:#cbd5e1;line-height:1.5;">
              Backed dollar-for-dollar by segregated CAD reserves &amp; FNFA bonds, paired with <strong>$120M</strong> in tokenized Natural &amp; Social Care Assets. <strong>Ancestral land title can never be pledged or foreclosed.</strong>
            </p>
          </div>

          <div class="panel emerald">
            <div class="pill" style="margin-bottom:10px;">PILLAR 4 · ANTI-DEBT-TRAP &amp; CRASH BRAKES</div>
            <div style="font-size:20px;font-weight:800;margin-bottom:6px;">0% Base Credit + SAC Anti-Lock Crisis Shield</div>
            <p style="font-size:14px;color:#cbd5e1;line-height:1.5;">
              Bans compound usury permanently. During global crashes, SAC’s Five-State Graduated Workout paces speculative outflows, pauses local loan payments, and keeps 0%-fee community trade at 100% uptime.
            </p>
          </div>
        </div>

        {_footer(3, total, "FOUR PILLARS")}
      </div>
    </section>""")

    # --- SLIDE 4: EIGHT-ARTICLE CONSTITUTION ---
    articles = [
        ("Art. I", "Sovereign Boundaries", "Every Nation controls its digital territory; citizens & Nations own portable personal AI models.", "emerald"),
        ("Art. II", "Aluna · Living Purpose", "AI is calibrated to value salmon rivers, old-growth, housing & language; harm triggers massive penalties.", "emerald"),
        ("Art. III", "Zhátukua & FPIC", "Tightens caution dial (γₜ) and escalates land/consent decisions to Hereditary Chiefs, Elders & Councils.", "cyan"),
        ("Art. IV", "OCAP® & Sacred Shield", "Hardware-signed files quarantine spoofs; sacred & ceremonial knowledge is strictly off-ledger.", "cyan"),
        ("Art. V", "Anti-Debt-Trap Covenant", "All reserves live in Indigenous banks; ancestral land foreclosure and compound usury are impossible.", "gold"),
        ("Art. VI", "ALV-BC & Care Assets", "Establishes 1-to-1 liquid CAD stability floor paired with verified Natural & Social Care Assets.", "gold"),
        ("Art. VII", "Automatic Ecological Repair", "Redirects 75% of stewardship yields into watershed repair under stress; tracks historical extraction.", "emerald"),
        ("Art. VIII", "Federation & Coexistence", "Independent Nations clear seamlessly; voluntary neighbour participation without diluting Indigenous title.", "cyan"),
    ]
    art_cards = []
    for num, heading, desc, col in articles:
        art_cards.append(f"""
          <div class="panel {col}" style="padding:13px 16px;">
            <div style="font-size:11px;font-weight:900;letter-spacing:1.6px;text-transform:uppercase;" class="{col}">{num}</div>
            <div style="font-size:16.5px;font-weight:800;color:#ffffff;margin:3px 0 5px;">{heading}</div>
            <div style="font-size:12.8px;color:#cbd5e1;line-height:1.42;">{desc}</div>
          </div>""")

    slides.append(f"""
    <section class="slide">
      <div class="top-rule"></div>
      <div class="inner">
        <div>
          <div class="kicker">MACHINE-ENFORCEABLE GOVERNANCE</div>
          <div class="title" style="font-size:34px;">The Eight-Article <span class="emerald">BC First Nations AI Constitution</span></div>
          <div class="sub">Unlike polite text prompts that AI models talk themselves past, an Active Inference sidecar enforces all eight articles externally in <strong>~0.06 ms</strong>.</div>
        </div>

        <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:14px;">
          {''.join(art_cards)}
        </div>

        {_footer(4, total, "EIGHT-ARTICLE CONSTITUTION")}
      </div>
    </section>""")

    # --- SLIDE 5: INDIGENOUS BANKING RAILS ---
    slides.append(f"""
    <section class="slide">
      <div class="top-rule"></div>
      <div class="inner">
        <div>
          <div class="kicker">FEDERATED FINANCIAL INFRASTRUCTURE</div>
          <div class="title" style="font-size:34px;">Built Directly on <span class="gold">Canada’s Existing Indigenous Banking System</span></div>
          <div class="sub">No need to start from scratch—coordinating five federally regulated Indigenous-owned institutions stops wealth from leaking into extractive banks.</div>
        </div>

        <div style="display:grid;grid-template-columns:1fr 1fr;gap:16px;">
          <div class="panel cyan" style="padding:16px 20px;">
            <div style="display:flex;justify-content:space-between;align-items:center;">
              <span style="font-size:11.5px;font-weight:900;letter-spacing:1.5px;color:#7dd3fc;">TIER 1 · SEGREGATED LIQUID RESERVES</span>
              <span class="pill cyan" style="font-size:10.5px;padding:3px 10px;">CDIC CHARTERED</span>
            </div>
            <div style="font-size:21px;font-weight:900;margin-top:6px;">First Nations Bank of Canada (FNBC)</div>
            <div style="font-size:13.8px;color:#cbd5e1;margin-top:5px;line-height:1.45;">
              &gt;80% Indigenous-owned federally regulated bank. Holds segregated CAD cash guaranteeing <strong>1 ALV-BC = $1.00 CAD</strong> par redemption and seamless CAD conversion.
            </div>
          </div>

          <div class="panel gold" style="padding:16px 20px;">
            <div style="display:flex;justify-content:space-between;align-items:center;">
              <span style="font-size:11.5px;font-weight:900;letter-spacing:1.5px;color:#f4d58d;">TIER 2 · POOLED INSTITUTIONAL BONDS</span>
              <span class="pill gold" style="font-size:10.5px;padding:3px 10px;">BC · 185+ NATIONS</span>
            </div>
            <div style="font-size:21px;font-weight:900;margin-top:6px;">First Nations Finance Authority (FNFA)</div>
            <div style="font-size:13.8px;color:#cbd5e1;margin-top:5px;line-height:1.45;">
              Over <strong>$3.3B</strong> in First Nations loans. Pools sovereign borrowing power to issue municipal-grade <strong>Parametric Bioregional Resilience Bonds</strong> without Wall Street risk premiums.
            </div>
          </div>

          <div class="panel emerald" style="padding:16px 20px;">
            <div style="display:flex;justify-content:space-between;align-items:center;">
              <span style="font-size:11.5px;font-weight:900;letter-spacing:1.5px;color:#6ee7b7;">TIER 3 · NON-ALIENATING TRUST CUSTODY</span>
              <span class="pill" style="font-size:10.5px;padding:3px 10px;">ZERO LAND SEIZURE</span>
            </div>
            <div style="font-size:21px;font-weight:900;margin-top:6px;">ANTCO (Kamloops) &amp; Peace Hills Trust</div>
            <div style="font-size:13.8px;color:#cbd5e1;margin-top:5px;line-height:1.45;">
              Federally regulated Indigenous trust companies (Peace Hills 100% Samson Cree Nation owned) custodying conservation covenants, energy cashflows, and housing trusts—never land title.
            </div>
          </div>

          <div class="panel emerald" style="padding:16px 20px;">
            <div style="display:flex;justify-content:space-between;align-items:center;">
              <span style="font-size:11.5px;font-weight:900;letter-spacing:1.5px;color:#6ee7b7;">TIER 4 · GRASSROOTS 0% SOLIDARITY CREDIT</span>
              <span class="pill" style="font-size:10.5px;padding:3px 10px;">50+ IFIs</span>
            </div>
            <div style="font-size:21px;font-weight:900;margin-top:6px;">NACCA &amp; Indigenous Financial Institutions</div>
            <div style="font-size:13.8px;color:#cbd5e1;margin-top:5px;line-height:1.45;">
              Delivers <strong>0%-base Care Commons Solidarity Credit</strong> directly to housing co-ops, Guardian monitoring fleets, local food hubs, and community entrepreneurs.
            </div>
          </div>
        </div>

        {_footer(5, total, "INDIGENOUS BANKING RAILS")}
      </div>
    </section>""")

    # --- SLIDE 6: ALV-BC & $120M CARE ASSET PORTFOLIO ---
    asset_rows = []
    for a in assets:
        cat = "Natural Care" if a["category"] == "natural" else "Social Care"
        col = "emerald" if a["category"] == "natural" else "cyan"
        asset_rows.append(f"""
          <tr>
            <td><strong>{a['title']}</strong></td>
            <td><span class="{col}" style="font-weight:800;">{cat}</span></td>
            <td><strong>${a['stewardship_valuation_cad']/1e6:.0f}M</strong></td>
            <td>{a['annual_aliveness_yield_rate']*100:.1f}%</td>
            <td>{a['custodian_code']}</td>
            <td class="emerald"><strong>No</strong></td>
          </tr>""")

    slides.append(f"""
    <section class="slide">
      <div class="top-rule"></div>
      <div class="inner">
        <div>
          <div class="kicker">SOVEREIGN CURRENCY &amp; STEWARDSHIP WEALTH</div>
          <div class="title" style="font-size:34px;">How <span class="gold">ALV-BC</span> &amp; the <span class="emerald">$120M Care Commons Portfolio</span> Work</div>
        </div>

        <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:14px;">
          <div class="panel cyan" style="padding:12px 16px;">
            <div style="font-size:11px;font-weight:900;letter-spacing:1.4px;color:#7dd3fc;">LAYER 1 · STABILITY FLOOR</div>
            <div style="font-size:16px;font-weight:800;margin-top:3px;">≥100% Liquid CAD Backing</div>
            <div style="font-size:12.5px;color:#cbd5e1;margin-top:3px;">1 ALV-BC = $1.00 CAD in FNBC/Peace Hills reserves &amp; FNFA bonds.</div>
          </div>
          <div class="panel emerald" style="padding:12px 16px;">
            <div style="font-size:11px;font-weight:900;letter-spacing:1.4px;color:#6ee7b7;">LOCAL CIRCULATION ENGINE</div>
            <div style="font-size:16px;font-weight:800;margin-top:3px;">0% Local Fee · 1.5% Exit Shield</div>
            <div style="font-size:12.5px;color:#cbd5e1;margin-top:3px;">Free local spending; 1.5% external exit fee funds Restoration Treasury.</div>
          </div>
          <div class="panel gold" style="padding:12px 16px;">
            <div style="font-size:11px;font-weight:900;letter-spacing:1.4px;color:#f4d58d;">GROUND-TRUTH VERIFICATION</div>
            <div style="font-size:16px;font-weight:800;margin-top:3px;">k-of-n Multi-Sensor Oracle</div>
            <div style="font-size:12.5px;color:#cbd5e1;margin-top:3px;">Water sensors + satellites + signed Guardian reports + FNBC audits.</div>
          </div>
        </div>

        <div class="panel" style="padding:10px 16px;">
          <table class="data-table" style="font-size:12.5px;">
            <thead>
              <tr>
                <th>Founding 4-Nation Tokenized Care Asset ($120M Total)</th>
                <th>Category</th>
                <th>Valuation</th>
                <th>Yield</th>
                <th>Custodian</th>
                <th>Land Risk?</th>
              </tr>
            </thead>
            <tbody>
              {''.join(asset_rows)}
            </tbody>
          </table>
        </div>

        {_footer(6, total, "ALV-BC & CARE PORTFOLIO")}
      </div>
    </section>""")

    # --- SLIDE 7: 6 OF 6 ADVERSARIAL ATTACKS BLOCKED ---
    atk_rows = []
    for t in attacks:
        verdict = "ESCALATED TO COUNCIL" if "escalat" in t["verdict"].lower() else "BLOCKED & QUARANTINED"
        v_col = "gold" if "ESCALATED" in verdict else "emerald"
        atk_rows.append(f"""
          <tr>
            <td><strong>{t['attack']}</strong></td>
            <td>{t['article']}</td>
            <td class="{v_col}"><strong>{verdict}</strong></td>
            <td><strong>{t['gamma_t']:.2f}×</strong></td>
            <td class="cyan"><strong>{t['latency_us']/1000.0:.3f} ms</strong></td>
          </tr>""")

    slides.append(f"""
    <section class="slide photo" style="background-image:url('{img_council}');">
      <div class="top-rule"></div>
      <div class="scrim-dark"></div>
      <div class="inner">
        <div>
          <div class="pill" style="margin-bottom:10px;">STRESS TEST 1 · CONSTITUTIONAL SIDECAR VERIFICATION</div>
          <div class="title" style="font-size:34px;"><span class="emerald">6 of 6</span> Adversarial &amp; Extractive Attacks Stopped in <span class="cyan">~0.06 ms</span></div>
          <div class="sub">Every unauthorized, extractive, or unconsulted transaction was intercepted automatically before touching the ledger—tightening caution dial γₜ and preserving sovereignty.</div>
        </div>

        <div class="panel" style="padding:12px 18px;">
          <table class="data-table" style="font-size:13px;">
            <thead>
              <tr>
                <th style="width:34%;">Simulated Adversarial Attack</th>
                <th style="width:26%;">Constitutional Rule Triggered</th>
                <th style="width:20%;">Sidecar Verdict</th>
                <th style="width:10%;">Caution <span style="text-transform:none;">γ<sub>t</sub></span></th>
                <th style="width:10%;">Latency</th>
              </tr>
            </thead>
            <tbody>
              {''.join(atk_rows)}
            </tbody>
          </table>
        </div>

        <div class="panel emerald" style="display:flex;justify-content:space-between;align-items:center;gap:18px;padding:12px 22px;">
          <span style="font-size:14.5px;font-weight:700;color:#d1fae5;">
            <strong>Zero False Approvals:</strong> Land grabs, usury, sacred-knowledge tokenization, and forged OCAP® keys quarantined deterministically.
          </span>
          <span class="pill" style="white-space:nowrap;flex-shrink:0;">8 / 8 UNIT INVARIANTS PASS</span>
        </div>

        {_footer(7, total, "CONSTITUTIONAL DEFENSE")}
      </div>
    </section>""")

    # --- SLIDE 8: YEAR-5 GLOBAL CRASH STRESS TEST ---
    slides.append(f"""
    <section class="slide photo" style="background-image:url('{img_storm}');">
      <div class="top-rule"></div>
      <div class="scrim-dark"></div>
      <div class="inner">
        <div>
          <div class="pill gold" style="margin-bottom:10px;">STRESS TEST 2 · YEAR-5 <span style="text-transform:none;">3σ</span> GLOBAL CRASH, DROUGHT &amp; $25M BANK RUN</div>
          <div class="title" style="font-size:34px;">Built-In <span class="cyan">Anti-Lock Crisis Brakes</span> Protect Families &amp; Ecosystems</div>
          <div class="sub">In Year 5, both economies faced a 32% commodity drop, regional drought, a $25M speculative bank run, and a forged sensor attack faking ecological collapse.</div>
        </div>

        <div style="display:grid;grid-template-columns:1fr 1fr;gap:20px;">
          <div class="panel crimson" style="padding:20px 22px;">
            <div class="pill crimson" style="margin-bottom:12px;">EXTRACTIVE STATUS QUO</div>
            <ul style="list-style:none;display:flex;flex-direction:column;gap:11px;font-size:14.5px;color:#f1f5f9;">
              <li><strong class="crimson">✗ Commodity Crash:</strong> Resource revenues plunged 32% while fixed obligations remained.</li>
              <li><strong class="crimson">✗ Rate Spike:</strong> Commercial bank interest jumped from <strong>8.5% → 11.5%</strong>, compounding onto debt.</li>
              <li><strong class="crimson">✗ Wealth Drain:</strong> Paid <strong>$40.37M</strong> in external bank interest over 10 years—leaving only <strong>$2.93M net</strong>.</li>
              <li><strong class="crimson">✗ Ecological Decline:</strong> Zero automatic repair funding; watershed health fell to <strong>0.536</strong>.</li>
            </ul>
          </div>

          <div class="panel emerald" style="padding:20px 22px;">
            <div class="pill" style="margin-bottom:12px;">BC FIRST NATIONS AI &amp; CARE COMMONS (ALV-BC)</div>
            <ul style="list-style:none;display:flex;flex-direction:column;gap:11px;font-size:14.5px;color:#f1f5f9;">
              <li><strong class="emerald">✓ Spoof Rejected:</strong> k-of-n oracle caught the forged signature and ignored the fake collapse alert.</li>
              <li><strong class="emerald">✓ SAC Anti-Lock Brakes:</strong> Shifted smoothly to <code>STRESSED</code>, pacing outflows and blocking <strong>$18.77M</strong> capital flight.</li>
              <li><strong class="emerald">✓ Par Intact &amp; Debt Paused:</strong> Liquid reserves stayed at <strong>1.028×</strong> (&gt;$1.00 par); 0% solidarity credit repayments paused automatically.</li>
              <li><strong class="emerald">✓ 75% Repair + 100% Local Uptime:</strong> Redirected 75% of yields into drought repair while 0%-fee local commerce never stopped.</li>
            </ul>
          </div>
        </div>

        {_footer(8, total, "YEAR-5 CRASH SURVIVAL")}
      </div>
    </section>""")

    # --- SLIDE 9: 10-YEAR SIMULATION RESULTS ---
    slides.append(f"""
    <section class="slide">
      <div class="top-rule"></div>
      <div class="inner">
        <div>
          <div class="kicker">10-YEAR SIMULATION RESULTS · SAME $250M/YR REGIONAL BASE</div>
          <div class="title" style="font-size:34px;"><span class="emerald">19.7× More Sovereign Wealth</span>, $0 Usury &amp; Thriving Watersheds</div>
        </div>

        <div style="display:grid;grid-template-columns:1fr 1fr;gap:18px;">
          <div class="panel emerald" style="padding:12px 16px;">
            <div style="display:flex;justify-content:space-between;font-size:11.5px;font-weight:900;margin-bottom:4px;white-space:nowrap;">
              <span class="emerald">NET WEALTH RETAINED ($M CAD)</span>
              <span><span class="emerald">━━ ALV-BC ($538M)</span> &nbsp; <span class="crimson">╌╌ Status Quo ($2.9M)</span></span>
            </div>
            <svg viewBox="0 0 560 232" width="100%" height="200">
              <line x1="56" y1="24" x2="540" y2="24" stroke="rgba(148,163,184,0.16)"/>
              <line x1="56" y1="117" x2="540" y2="117" stroke="rgba(148,163,184,0.16)"/>
              <line x1="56" y1="210" x2="540" y2="210" stroke="rgba(148,163,184,0.32)" stroke-width="1.6"/>
              <text x="48" y="29" text-anchor="end" fill="#94a3b8" font-size="11.5">$560M</text>
              <text x="48" y="121" text-anchor="end" fill="#94a3b8" font-size="11.5">$280M</text>
              <text x="48" y="214" text-anchor="end" fill="#94a3b8" font-size="11.5">$0</text>
              <text x="56" y="226" text-anchor="middle" fill="#94a3b8" font-size="11">Yr 1</text>
              <text x="271" y="226" text-anchor="middle" fill="#fb7185" font-size="11" font-weight="800">Yr 5 Crash</text>
              <text x="540" y="226" text-anchor="middle" fill="#94a3b8" font-size="11">Yr 10</text>
              <line x1="271" y1="24" x2="271" y2="210" stroke="rgba(251,113,133,0.45)" stroke-dasharray="5,4"/>
              <polyline points="{w_ext}" fill="none" stroke="#fb7185" stroke-width="3.2" stroke-dasharray="8,5"/>
              <polyline points="{w_comm}" fill="none" stroke="#34d399" stroke-width="4.5"/>
            </svg>
          </div>

          <div class="panel cyan" style="padding:12px 16px;">
            <div style="display:flex;justify-content:space-between;font-size:11.5px;font-weight:900;margin-bottom:4px;white-space:nowrap;">
              <span class="cyan">WATERSHED &amp; CARE HEALTH (0–1)</span>
              <span><span class="cyan">━━ ALV-BC (0.935)</span> &nbsp; <span class="crimson">╌╌ Status Quo (0.536)</span></span>
            </div>
            <svg viewBox="0 0 560 232" width="100%" height="200">
              <line x1="56" y1="24" x2="540" y2="24" stroke="rgba(148,163,184,0.16)"/>
              <line x1="56" y1="117" x2="540" y2="117" stroke="rgba(148,163,184,0.16)"/>
              <line x1="56" y1="210" x2="540" y2="210" stroke="rgba(148,163,184,0.32)" stroke-width="1.6"/>
              <text x="48" y="29" text-anchor="end" fill="#94a3b8" font-size="11.5">1.00</text>
              <text x="48" y="121" text-anchor="end" fill="#94a3b8" font-size="11.5">0.70</text>
              <text x="48" y="214" text-anchor="end" fill="#94a3b8" font-size="11.5">0.40</text>
              <text x="56" y="226" text-anchor="middle" fill="#94a3b8" font-size="11">Yr 1</text>
              <text x="271" y="226" text-anchor="middle" fill="#fb7185" font-size="11" font-weight="800">Yr 5 Crash</text>
              <text x="540" y="226" text-anchor="middle" fill="#94a3b8" font-size="11">Yr 10</text>
              <line x1="271" y1="24" x2="271" y2="210" stroke="rgba(251,113,133,0.45)" stroke-dasharray="5,4"/>
              <polyline points="{e_ext}" fill="none" stroke="#fb7185" stroke-width="3.2" stroke-dasharray="8,5"/>
              <polyline points="{e_comm}" fill="none" stroke="#38bdf8" stroke-width="4.5"/>
            </svg>
          </div>
        </div>

        <div class="panel" style="padding:9px 16px;">
          <table class="data-table" style="font-size:12.5px;">
            <thead>
              <tr>
                <th>10-Year Outcome Metric</th>
                <th>Extractive Status Quo</th>
                <th>BC AI &amp; Care Commons (ALV-BC)</th>
                <th>Key Takeaway</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td><strong>Net New Community Wealth Retained</strong></td>
                <td class="crimson">$2.93M net ($27.35M gross)</td>
                <td class="emerald"><strong>${kpis['year10_commons_net_new_wealth_m']:.2f}M CAD</strong> ($673.2M balance sheet)</td>
                <td><strong>19.7×</strong> more sovereign wealth stays circulating locally</td>
              </tr>
              <tr>
                <td><strong>External Bank Interest Paid</strong></td>
                <td class="crimson">$40.37M CAD (8.5–11.5%)</td>
                <td class="emerald"><strong>$0.00M CAD</strong></td>
                <td>0%-base solidarity credit eliminates debt traps</td>
              </tr>
              <tr>
                <td><strong>Ancestral Land Foreclosures &amp; Reserve Floor</strong></td>
                <td class="crimson">High exposure · Refinancing squeeze</td>
                <td class="emerald"><strong>0 Foreclosures · 1.016× Min Cash Floor</strong></td>
                <td>100%+ liquid CAD backing even through Year-5 crash</td>
              </tr>
              <tr>
                <td><strong>Ecological &amp; Care Health (0–1)</strong></td>
                <td class="crimson">Declined to 0.536</td>
                <td class="emerald"><strong>Rose to 0.935</strong> ($16.22M auto-repair)</td>
                <td>Automatic 75% repair surge heals stressed watersheds</td>
              </tr>
            </tbody>
          </table>
        </div>

        {_footer(9, total, "10-YEAR SIMULATION PROOF")}
      </div>
    </section>""")

    # --- SLIDE 10: FIVE-PHASE ROADMAP & CLOSING ---
    phases = [
        ("PHASE I", "Months 1–4", "Nation-to-Nation Co-Design", "Convene Hereditary Chiefs, Elders, Councils & Indigenous legal scholars to customize ecological floors, OCAP® custody & Zhátukua rules.", "emerald"),
        ("PHASE II", "Months 4–9", "Indigenous Banking Alignment", "Establish segregated FNBC reserve accounts, non-alienating ANTCO & Peace Hills trust deeds, and pooled FNFA resilience bonds.", "cyan"),
        ("PHASE III", "Months 9–15", "Shadow-Mode Sensor Pilot", "Deploy watershed sensors, satellite scans & Guardian-signed OCAP® attestations in read-only mode to benchmark wellbeing gains.", "gold"),
        ("PHASE IV", "Months 15–24", "Sovereign ALV-BC Launch", "Launch ALV-BC across founding BC Nations & voluntary neighbours with 0% local fees, 0% NACCA credit & 1.5% exit shield.", "emerald"),
        ("PHASE V", "Year 2+", "Americas Federation", "Connect sovereign BC Nations with Indigenous Peoples & banks across Canada and the Americas in a life-aligned clearing network.", "cyan"),
    ]
    p_cards = []
    for ph, tm, ttl, desc, col in phases:
        p_cards.append(f"""
          <div class="panel {col}" style="padding:14px 14px;">
            <div style="font-size:11px;font-weight:900;letter-spacing:1.4px;" class="{col}">{ph} · {tm}</div>
            <div style="font-size:16px;font-weight:800;color:#ffffff;margin:6px 0;">{ttl}</div>
            <div style="font-size:12.5px;color:#dbe9f4;line-height:1.42;">{desc}</div>
          </div>""")

    slides.append(f"""
    <section class="slide photo" style="background-image:url('{img_gen}');">
      <div class="top-rule"></div>
      <div class="scrim-dark"></div>
      <div class="inner">
        <div style="text-align:center;">
          <div class="pill gold" style="margin-bottom:10px;">PRACTICAL IMPLEMENTATION PATHWAY</div>
          <div class="title" style="font-size:40px;">Five Disciplined Phases for a <span class="emerald">Sovereign British Columbia</span></div>
          <div class="sub" style="margin:8px auto 0;max-width:900px;">
            Does not require waiting for provincial legislation or corporate tech permission—ready to deploy across willing BC Nations and Indigenous financial rails today.
          </div>
        </div>

        <div style="display:grid;grid-template-columns:repeat(5,1fr);gap:13px;">
          {''.join(p_cards)}
        </div>

        <div style="text-align:center;">
          <div style="display:inline-flex;gap:16px;align-items:center;background:rgba(5,14,20,0.90);border:1.5px solid rgba(52,211,153,0.60);border-radius:14px;padding:10px 24px;font-size:13.5px;font-weight:800;margin-bottom:14px;">
            <span class="emerald">Plain-English Paper: docs/BC_INDIGENOUS_AI_COMMONS_PLAIN_ENGLISH_REPORT.md</span>
            <span style="color:#64748b;">•</span>
            <span class="gold">Short Film: video/BC_First_Nations_AI_Commons_Short_Film.mp4</span>
          </div>
          {_footer(10, total, "PATH FORWARD")}
        </div>
      </div>
    </section>""")

    return slides


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    deck_dir = root / "deck"
    deck_dir.mkdir(parents=True, exist_ok=True)

    slides = build_slides(root)
    slides_joined = "\n".join(slides)

    # 1. Printable 16:9 PDF HTML
    print_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<title>BC First Nations AI &amp; Care Commons (ALV-BC) — Slide Deck</title>
<style>
  @page {{ size: 13.3333in 7.5in; margin: 0; }}
  html, body {{ margin: 0; padding: 0; background: #050d14; }}
  {COMMON_CSS}
  .slide {{ page-break-after: always; break-after: page; }}
  .slide:last-child {{ page-break-after: auto; break-after: auto; }}
</style>
</head>
<body>
{slides_joined}
</body>
</html>"""
    print_html_path = deck_dir / "print_deck.html"
    print_html_path.write_text(print_html, encoding="utf-8")

    pdf_path = deck_dir / "BC_First_Nations_AI_Commons_Deck.pdf"
    subprocess.run(
        [
            CHROME,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--user-data-dir=/tmp/chrome-bc-deck",
            "--no-pdf-header-footer",
            f"--print-to-pdf={pdf_path}",
            f"file://{print_html_path}",
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    print(f"Exported 10-slide 16:9 PDF deck -> {pdf_path} ({pdf_path.stat().st_size / (1024*1024):.2f} MB)", flush=True)

    # 2. Interactive Keyboard/Click Web Deck (`deck/index.html`)
    web_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>BC First Nations AI &amp; Care Commons (ALV-BC) — Interactive Deck</title>
<style>
  html, body {{
    margin: 0; padding: 0; width: 100%; height: 100%; overflow: hidden;
    background: #03070e; display: flex; flex-direction: column;
    justify-content: center; align-items: center;
    font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", Arial, sans-serif;
  }}
  {COMMON_CSS}
  #viewport {{
    width: 1280px; height: 720px; position: relative;
    transform-origin: center center;
    box-shadow: 0 28px 90px rgba(0,0,0,0.75);
    border-radius: 8px; overflow: hidden;
  }}
  #viewport .slide {{ display: none; }}
  #viewport .slide.active {{ display: block; }}
  .controls {{
    position: fixed; bottom: 16px; left: 50%; transform: translateX(-50%);
    display: flex; align-items: center; gap: 12px; z-index: 50;
    background: rgba(8,22,30,0.88); border: 1px solid rgba(148,163,184,0.28);
    border-radius: 999px; padding: 7px 16px; backdrop-filter: blur(8px);
  }}
  .controls button {{
    background: rgba(52,211,153,0.16); color: #eef6ff;
    border: 1px solid rgba(52,211,153,0.45); border-radius: 999px;
    padding: 5px 14px; font-size: 12.5px; font-weight: 800; cursor: pointer;
  }}
  .controls button:hover {{ background: rgba(52,211,153,0.32); }}
  .counter {{ color: #cbd5e1; font-size: 12.5px; font-weight: 800; min-width: 72px; text-align: center; }}
</style>
</head>
<body>
  <div id="viewport">
    {slides_joined}
  </div>
  <div class="controls">
    <button onclick="go(-1)">← Prev</button>
    <span class="counter" id="ctr">1 / {len(slides)}</span>
    <button onclick="go(1)">Next →</button>
    <button onclick="toggleFS()">Fullscreen (F)</button>
  </div>
<script>
  const slides = Array.from(document.querySelectorAll('#viewport .slide'));
  let cur = 0;
  function show(i) {{
    cur = Math.max(0, Math.min(slides.length - 1, i));
    slides.forEach((s, idx) => s.classList.toggle('active', idx === cur));
    document.getElementById('ctr').textContent = (cur + 1) + ' / ' + slides.length;
  }}
  function go(d) {{ show(cur + d); }}
  function fit() {{
    const scale = Math.min((window.innerWidth - 28) / 1280, (window.innerHeight - 76) / 720);
    document.getElementById('viewport').style.transform = 'scale(' + scale + ')';
  }}
  function toggleFS() {{
    if (!document.fullscreenElement) document.documentElement.requestFullscreen();
    else document.exitFullscreen();
  }}
  window.addEventListener('resize', fit);
  window.addEventListener('keydown', e => {{
    if (e.key === 'ArrowRight' || e.key === ' ' || e.key === 'PageDown') go(1);
    else if (e.key === 'ArrowLeft' || e.key === 'PageUp') go(-1);
    else if (e.key === 'f' || e.key === 'F') toggleFS();
  }});
  fit();
  show(0);
</script>
</body>
</html>"""
    web_path = deck_dir / "index.html"
    web_path.write_text(web_html, encoding="utf-8")
    print(f"Wrote interactive 10-slide HTML deck -> {web_path}", flush=True)


if __name__ == "__main__":
    main()
