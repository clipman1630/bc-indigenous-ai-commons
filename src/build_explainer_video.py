"""
Build narrated 1080p HD explainer video (MP4) for the BC First Nations AI & Care Commons (ALV-BC).

Pipeline (zero external Python dependencies):
  1. Synthesize 8 clean narrated voiceover clips via macOS `say` (Samantha, 168 wpm) + `afconvert` (AAC .m4a).
  2. Measure exact audio durations via stdlib `aifc`.
  3. Generate 8 broadcast-quality 1920x1080 widescreen HTML slides incorporating custom
     Pacific Northwest bioregional artwork and live verified 10-year simulation charts,
     and screenshot them at exact 1920x1080 via headless Chrome.
  4. Write `video/manifest.json` and invoke native AVFoundation `video/compose_video`
     to encode 1080p 30fps H.264 MP4 with Ken Burns zoom, smooth crossfades, and AAC audio.
"""

from __future__ import annotations

import json
import subprocess
import wave
from pathlib import Path
from typing import Dict, List


CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


SCENES: List[Dict[str, str]] = [
    {
        "id": "01_crossroads",
        "kicker": "01 · BRITISH COLUMBIA AT A HISTORIC CROSSROADS",
        "narration": (
            "British Columbia stands at a historic crossroads. Roughly ninety-five percent of the province "
            "is unceded Indigenous territory, yet over the past century and a half, trillions of dollars in "
            "timber, minerals, energy, and salmon wealth have flowed outward, returning roughly a penny on "
            "the dollar to First Nations. Today, corporate artificial intelligence threatens to repeat that "
            "same extraction in digital form."
        ),
    },
    {
        "id": "02_aluna_coexistence",
        "kicker": "02 · LIVING THOUGHT, LIMITS & PEACEFUL COEXISTENCE",
        "narration": (
            "We built a working alternative: the British Columbia First Nations AI and Care Commons. "
            "Grounded in BC Indigenous relational law, the Two Row Wampum, the twenty-twenty-four Rising Tide "
            "Haida agreement, and the Kogui Elders' teaching of Aluna, living thought before matter, this "
            "system proves that true intelligence must protect the origin of life while respecting the "
            "security of neighbouring family homes."
        ),
    },
    {
        "id": "03_constitution",
        "kicker": "03 · THE 8-ARTICLE HOMEOSTATIC AI CONSTITUTION",
        "narration": (
            "Polite written rules fail when AI models face pressure. So we encoded an eight-article First "
            "Nations Constitution directly into a mathematical safety governor that checks every action in "
            "under a tenth of a millisecond. Every file requires a Nation-signed OCAP cryptographic stamp. "
            "Sacred ceremonial knowledge stays strictly off-ledger. Whenever consent is missing, the system "
            "automatically halts and escalates to Hereditary Chiefs, Elders, and Councils."
        ),
    },
    {
        "id": "04_indigenous_banking",
        "kicker": "04 · COORDINATING CANADA'S INDIGENOUS BANKING SYSTEM",
        "narration": (
            "First Nations do not have to build a banking system from scratch. Canada already has federally "
            "regulated Indigenous-owned institutions. By coordinating First Nations Bank of Canada, the First "
            "Nations Finance Authority, All Nations Trust Company, Peace Hills Trust, and NACCA's fifty-plus "
            "Indigenous financial institutions, wealth stays circulating inside First Nations instead of "
            "leaking outward."
        ),
    },
    {
        "id": "05_aliveness_stablecoin",
        "kicker": "05 · THE ALIVENESS STABLECOIN (ALV-BC) & CARE ASSETS",
        "narration": (
            "Through these Indigenous banks, the Commons issues the Aliveness Stablecoin, A-L-V B-C. Every "
            "coin is backed at least dollar-for-dollar by liquid Canadian cash and sovereign bonds, preventing "
            "crypto crashes. Alongside that safety floor sit one hundred twenty million dollars in tokenized "
            "natural and social care assets: old-growth forests, wild salmon watersheds, clean energy, "
            "zero-interest timber housing, and living languages, with zero risk of land foreclosure."
        ),
    },
    {
        "id": "06_stress_test",
        "kicker": "06 · BLOCKING EXPLOITATION & SURVIVING GLOBAL CRASHES",
        "narration": (
            "We stress-tested the live software against six real-world threats, including land-foreclosure "
            "loans, fourteen-point-five percent usury, sacred-knowledge theft, and data spoofing. Every single "
            "attack was stopped automatically. Then we simulated a severe Year-Five global financial crash and "
            "panic run. Built-in anti-lock brakes paced speculative exits, auto-paused community loan "
            "repayments, shifted seventy-five percent of yields to watershed repair, and kept zero-fee local "
            "commerce running at one hundred percent uptime."
        ),
    },
    {
        "id": "07_ten_year_results",
        "kicker": "07 · VERIFIED 10-YEAR RESULTS: SOVEREIGNTY VS. EXTRACTION",
        "narration": (
            "Across ten years on the exact same regional economic base, the results are unmistakable. The Care "
            "Commons retained five hundred thirty-eight million dollars in net new community wealth, nearly "
            "twenty times the extractive revenue share, paid zero dollars in bank usury, suffered zero land "
            "foreclosures, kept cash reserves above one hundred percent, and lifted watershed and community "
            "aliveness to zero-point-nine-four."
        ),
    },
    {
        "id": "08_roadmap_closing",
        "kicker": "08 · FIVE-PHASE PATH FORWARD FOR BRITISH COLUMBIA",
        "narration": (
            "This architecture is ready to launch in five clear phases: Nation-to-Nation consensus, Indigenous "
            "banking alignment, a shadow-mode sensor pilot, sovereign mainnet launch, and federation across "
            "the Americas. A self-reliant, non-extractive future, built for the well-being of our children, "
            "our grandchildren, and all the generations yet unborn."
        ),
    },
]


def _svg_chart_dark(
    title: str,
    label_a: str,
    color_a: str,
    vals_a: list,
    label_b: str,
    color_b: str,
    vals_b: list,
    max_y: float,
    fmt: str,
) -> str:
    w, h = 760, 420
    pad_l, pad_r, pad_t, pad_b = 84, 28, 48, 52
    pw, ph = w - pad_l - pad_r, h - pad_t - pad_b
    n = len(vals_a)
    sx = lambda i: pad_l + (i / (n - 1)) * pw
    sy = lambda v: pad_t + ph - (v / max_y) * ph

    parts = [f'<svg viewBox="0 0 {w} {h}" width="100%" style="display:block;">']
    for t in range(5):
        v = (max_y * t) / 4.0
        yy = sy(v)
        lbl = f"${int(round(v))}M" if fmt == "money" else f"{v:.2f}"
        parts.append(f'<line x1="{pad_l}" y1="{yy:.1f}" x2="{w-pad_r}" y2="{yy:.1f}" stroke="#264752" stroke-width="1.2" stroke-dasharray="4,4"/>')
        parts.append(f'<text x="{pad_l-12}" y="{yy+6:.1f}" text-anchor="end" fill="#9db6bc" font-size="16" font-weight="600">{lbl}</text>')
    for i in range(n):
        parts.append(f'<text x="{sx(i):.1f}" y="{h-14}" text-anchor="middle" fill="#9db6bc" font-size="16" font-weight="600">Y{i+1}</text>')

    cx = sx(4)
    parts.append(f'<rect x="{cx-26:.1f}" y="{pad_t}" width="52" height="{ph}" fill="rgba(239,71,111,0.16)" rx="6"/>')
    parts.append(f'<text x="{cx:.1f}" y="{pad_t+22}" text-anchor="middle" fill="#ff7597" font-size="13" font-weight="800">3σ CRASH</text>')

    pa = " ".join(("M" if i == 0 else "L") + f"{sx(i):.1f},{sy(v):.1f}" for i, v in enumerate(vals_a))
    pb = " ".join(("M" if i == 0 else "L") + f"{sx(i):.1f},{sy(v):.1f}" for i, v in enumerate(vals_b))
    parts.append(f'<path d="{pa}" fill="none" stroke="{color_a}" stroke-width="5"/>')
    parts.append(f'<path d="{pb}" fill="none" stroke="{color_b}" stroke-width="4" stroke-dasharray="8,6"/>')
    for i, v in enumerate(vals_a):
        parts.append(f'<circle cx="{sx(i):.1f}" cy="{sy(v):.1f}" r="6" fill="{color_a}"/>')
    for i, v in enumerate(vals_b):
        parts.append(f'<circle cx="{sx(i):.1f}" cy="{sy(v):.1f}" r="5" fill="{color_b}"/>')

    parts.append(f'<rect x="{pad_l}" y="10" width="16" height="16" rx="3" fill="{color_a}"/>')
    parts.append(f'<text x="{pad_l+24}" y="24" fill="#eef4f2" font-size="16" font-weight="700">{label_a}</text>')
    parts.append(f'<rect x="{pad_l+340}" y="10" width="16" height="16" rx="3" fill="{color_b}"/>')
    parts.append(f'<text x="{pad_l+364}" y="24" fill="#b8ccd1" font-size="16" font-weight="600">{label_b}</text>')
    parts.append("</svg>")
    return f'<div class="chart-box"><div class="chart-heading">{title}</div>' + "".join(parts) + "</div>"


def _frame_shell(idx: int, total: int, kicker: str, body_html: str, bg_img: str = "") -> str:
    pct = int(round(((idx + 1) / total) * 100))
    bg_css = (
        f"background: url('file://{bg_img}') center/cover no-repeat;"
        if bg_img
        else "background: radial-gradient(circle at 82% 18%, #183b46 0%, #091519 62%);"
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html {{
    width: 1920px; height: 1080px; overflow: hidden; background: #091519;
  }}
  body {{
    width: 1920px; height: 1080px; overflow: hidden;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    color: #f0f6f5;
    {bg_css}
    position: relative;
  }}
  .scrim-right {{
    position: absolute; inset: 0;
    background: linear-gradient(90deg, rgba(7,18,22,0.45) 0%, rgba(7,18,22,0.84) 44%, rgba(7,18,22,0.94) 100%);
  }}
  .scrim-full {{
    position: absolute; inset: 0;
    background: linear-gradient(180deg, rgba(7,18,22,0.82) 0%, rgba(7,18,22,0.74) 50%, rgba(7,18,22,0.92) 100%);
  }}
  .top-bar {{
    position: absolute; top: 0; left: 0; right: 0; height: 8px;
    background: linear-gradient(90deg, #d97742, #e9c46a, #2ec4b6, #52b788);
    z-index: 10;
  }}
  .canvas {{
    position: relative; z-index: 5;
    width: 1920px; height: 1080px;
    padding: 66px 86px 76px;
    display: flex; flex-direction: column; justify-content: space-between;
  }}
  .kicker {{
    font-size: 20px; font-weight: 800; letter-spacing: 2.6px; text-transform: uppercase;
    color: #e9c46a; margin-bottom: 14px;
  }}
  .h1-hero {{ font-size: 72px; font-weight: 900; line-height: 1.08; letter-spacing: -1px; margin-bottom: 22px; }}
  .h1 {{ font-size: 56px; font-weight: 850; line-height: 1.12; letter-spacing: -0.6px; margin-bottom: 18px; }}
  .lead {{ font-size: 27px; color: #cde0e4; line-height: 1.44; max-width: 1380px; }}
  .accent-teal {{ color: #2ec4b6; }}
  .accent-gold {{ color: #e9c46a; }}
  .accent-moss {{ color: #6ee7b7; }}
  .accent-cedar {{ color: #f4a261; }}
  .accent-danger {{ color: #ff6b8b; }}

  .stat-strip {{ display: flex; gap: 22px; margin-top: 34px; }}
  .stat-card {{
    flex: 1; background: rgba(15,34,40,0.88); border: 1.5px solid rgba(46,196,182,0.35);
    border-top: 5px solid #2ec4b6; border-radius: 16px; padding: 24px 28px;
  }}
  .stat-card.cedar {{ border-top-color: #d97742; border-color: rgba(217,119,66,0.45); }}
  .stat-card.danger {{ border-top-color: #ef476f; border-color: rgba(239,71,111,0.45); }}
  .stat-card.moss {{ border-top-color: #52b788; border-color: rgba(82,183,136,0.45); }}
  .stat-lbl {{ font-size: 16px; text-transform: uppercase; letter-spacing: 1.4px; color: #9db6bc; font-weight: 700; }}
  .stat-val {{ font-size: 54px; font-weight: 900; margin: 8px 0 6px; }}
  .stat-sub {{ font-size: 18px; color: #bfd4d8; }}

  .grid-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 28px; }}
  .grid-4 {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 20px; }}
  .grid-5 {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 18px; }}

  .panel {{
    background: rgba(16,37,44,0.92); border: 1.5px solid #254b56;
    border-radius: 18px; padding: 26px 28px;
  }}
  .article {{
    background: rgba(16,37,44,0.94); border: 1.5px solid #254b56;
    border-left: 6px solid #2ec4b6; border-radius: 14px; padding: 22px 24px;
  }}
  .article h3 {{ font-size: 22px; color: #e9c46a; margin-bottom: 8px; }}
  .article p {{ font-size: 19px; color: #d4e4e7; line-height: 1.38; }}

  .quote {{
    background: rgba(233,196,106,0.12); border-left: 7px solid #e9c46a;
    border-radius: 0 18px 18px 0; padding: 32px 38px;
    font-size: 32px; font-style: italic; line-height: 1.42; color: #fff8e7;
    margin: 26px 0;
  }}
  .quote-attr {{ font-style: normal; font-size: 20px; color: #e9c46a; font-weight: 700; margin-top: 14px; display: block; }}

  .pill {{
    display: inline-block; padding: 7px 16px; border-radius: 999px;
    font-size: 17px; font-weight: 800; letter-spacing: 0.5px;
    background: rgba(46,196,182,0.16); color: #5eead4; border: 1.5px solid rgba(46,196,182,0.45);
  }}
  .pill.moss {{ background: rgba(82,183,136,0.18); color: #6ee7b7; border-color: rgba(82,183,136,0.5); }}
  .pill.danger {{ background: rgba(239,71,111,0.20); color: #ff85a1; border-color: rgba(239,71,111,0.5); }}
  .pill.gold {{ background: rgba(233,196,106,0.20); color: #fde68a; border-color: rgba(233,196,106,0.5); }}

  .chart-box {{
    background: rgba(14,32,38,0.95); border: 1.5px solid #264d59;
    border-radius: 18px; padding: 24px 26px 16px;
  }}
  .chart-heading {{ font-size: 22px; font-weight: 800; color: #f0f6f5; margin-bottom: 10px; }}

  .bank-card {{
    background: rgba(16,37,44,0.95); border: 1.5px solid #28515d;
    border-top: 6px solid #e9c46a; border-radius: 16px; padding: 24px 22px;
    display: flex; flex-direction: column; justify-content: space-between;
  }}
  .bank-code {{ font-size: 18px; font-weight: 900; color: #e9c46a; letter-spacing: 1.5px; }}
  .bank-name {{ font-size: 24px; font-weight: 800; margin: 8px 0 8px; line-height: 1.2; }}
  .bank-role {{ font-size: 18px; color: #c4d8dc; line-height: 1.38; margin-bottom: 18px; }}
  .bank-val {{ font-size: 22px; font-weight: 800; color: #2ec4b6; border-top: 1px solid #28515d; padding-top: 12px; }}

  .attack-row {{
    display: flex; align-items: center; justify-content: space-between;
    padding: 15px 20px; border-radius: 12px;
    background: rgba(11,26,31,0.85); border: 1px solid #234650; margin-bottom: 12px;
    font-size: 20px;
  }}

  .footer {{
    display: flex; align-items: center; justify-content: space-between;
    border-top: 1px solid rgba(157,182,188,0.28); padding-top: 16px;
    font-size: 18px; color: #9db6bc;
  }}
  .progress-track {{
    width: 320px; height: 8px; background: rgba(255,255,255,0.14); border-radius: 999px; overflow: hidden;
  }}
  .progress-fill {{ width: {pct}%; height: 100%; background: linear-gradient(90deg, #e9c46a, #2ec4b6); }}
</style>
</head>
<body>
  <div class="top-bar"></div>
  {body_html}
</body>
</html>"""


def render_slides_and_audio() -> Path:
    root = Path(__file__).resolve().parent.parent
    data = json.loads((root / "data" / "simulation_results.json").read_text(encoding="utf-8"))
    kpis = data["summary_kpis"]
    timeline = data["yearly_timeline"]
    attacks = data["adversarial_constitutional_tests"]
    banks = data["banking_federation_final"]["institutions"]

    video_dir = root / "video"
    assets_dir = video_dir / "assets"
    slides_dir = video_dir / "slides"
    audio_dir = video_dir / "audio"
    slides_dir.mkdir(parents=True, exist_ok=True)
    audio_dir.mkdir(parents=True, exist_ok=True)

    bg_crossroads = str(assets_dir / "bg_crossroads.jpg")
    bg_commons = str(assets_dir / "bg_care_commons.jpg")
    bg_future = str(assets_dir / "bg_future_watershed.jpg")

    # Build HTML for each of the 8 1920x1080 slides
    slide_bodies: Dict[str, tuple] = {}

    # 1. Crossroads
    slide_bodies["01_crossroads"] = (
        bg_crossroads,
        f"""
        <div class="scrim-right"></div>
        <div class="canvas">
          <div style="margin-left: 520px; margin-top: 48px;">
            <div class="kicker">01 · BRITISH COLUMBIA AT A HISTORIC CROSSROADS</div>
            <div class="h1-hero">A Sovereign Future for<br/><span class="accent-teal">British Columbia First Nations</span></div>
            <div class="lead" style="max-width: 1180px;">
              The <strong>AI &amp; Care Commons</strong> and <strong>Aliveness Stablecoin (ALV-BC)</strong>:
              ending a 175-year one-way wealth funnel and building a non-extractive, Indigenous-owned digital and financial economy.
            </div>
            <div class="stat-strip">
              <div class="stat-card cedar">
                <div class="stat-lbl">Unceded Territory</div>
                <div class="stat-val accent-gold">~95%</div>
                <div class="stat-sub">Of BC never surrendered by treaty</div>
              </div>
              <div class="stat-card danger">
                <div class="stat-lbl">Historical Extraction</div>
                <div class="stat-val accent-danger">$2–3T</div>
                <div class="stat-sub">$34B+/yr exports ($93M every day)</div>
              </div>
              <div class="stat-card danger">
                <div class="stat-lbl">Revenue Shared Back</div>
                <div class="stat-val accent-danger">1.13%</div>
                <div class="stat-sub">~$385.6M/yr while 98.87% leaks out</div>
              </div>
            </div>
          </div>
          <div class="footer">
            <span>BC First Nations AI &amp; Care Commons · Aliveness Stablecoin (ALV-BC)</span>
            <div style="display:flex;align-items:center;gap:16px"><span>01 / 08</span><div class="progress-track"><div class="progress-fill"></div></div></div>
          </div>
        </div>""",
    )

    # 2. Aluna & Coexistence
    slide_bodies["02_aluna_coexistence"] = (
        bg_future,
        """
        <div class="scrim-full"></div>
        <div class="canvas">
          <div>
            <div class="kicker">02 · LIVING THOUGHT, ECOLOGICAL LIMITS &amp; PEACEFUL COEXISTENCE</div>
            <div class="h1">True Intelligence Protects the <span class="accent-moss">Origin of Life</span></div>
            <div class="quote">
              “A technology cannot be called intelligent if it contaminates water, destroys territories, consumes without limit, concentrates power, replaces human responsibility, or uses the knowledge of peoples without their consent.”
              <span class="quote-attr">— Kággaba (Kogui) Elders of Gonawindua · Aluna (Living Thought) &amp; Zhátukua (Council Consultation)</span>
            </div>
            <div class="grid-4" style="margin-top:26px;">
              <div class="panel">
                <div class="pill moss" style="margin-bottom:12px;">TSAWALK</div>
                <h3 style="font-size:24px;margin-bottom:8px;">Everything Is One</h3>
                <p style="font-size:19px;color:#c7dce0;">Watersheds, wild salmon, cedar forests, and human communities form a single living whole.</p>
              </div>
              <div class="panel">
                <div class="pill gold" style="margin-bottom:12px;">TWO ROW WAMPUM</div>
                <h3 style="font-size:24px;margin-bottom:8px;">Parallel Sovereignty</h3>
                <p style="font-size:19px;color:#c7dce0;">Distinct Peoples travel the river of life side by side without seeking to dominate one another.</p>
              </div>
              <div class="panel">
                <div class="pill" style="margin-bottom:12px;">RISING TIDE (2024)</div>
                <h3 style="font-size:24px;margin-bottom:8px;">Haida Coexistence</h3>
                <p style="font-size:19px;color:#c7dce0;">Recognizes ancestral Aboriginal title while protecting the security of non-Indigenous family homes.</p>
              </div>
              <div class="panel">
                <div class="pill moss" style="margin-bottom:12px;">CARE COMMONS</div>
                <h3 style="font-size:24px;margin-bottom:8px;">Sovereign AI Models</h3>
                <p style="font-size:19px;color:#c7dce0;">Every citizen and Nation retains an inalienable, portable AI world model free from surveillance.</p>
              </div>
            </div>
          </div>
          <div class="footer">
            <span>Grounded in BC Indigenous Legal Orders · UNDRIP · First Nations OCAP®</span>
            <div style="display:flex;align-items:center;gap:16px"><span>02 / 08</span><div class="progress-track"><div class="progress-fill"></div></div></div>
          </div>
        </div>""",
    )

    # 3. 8-Article Homeostatic AI Constitution
    slide_bodies["03_constitution"] = (
        "",
        f"""
        <div class="canvas">
          <div>
            <div style="display:flex;justify-content:space-between;align-items:flex-end;margin-bottom:20px;">
              <div>
                <div class="kicker">03 · THE 8-ARTICLE HOMEOSTATIC AI CONSTITUTION</div>
                <div class="h1" style="margin-bottom:0;">Enforced in <span class="accent-teal">{kpis["sidecar_avg_latency_us"]:.0f} Microseconds</span> — Not Fragile Text Rules</div>
              </div>
              <div style="display:flex;gap:12px;">
                <span class="pill">Active Inference G(π)</span>
                <span class="pill gold">Dynamic Caution γₜ</span>
                <span class="pill moss">OCAP® HMAC Stamps</span>
              </div>
            </div>
            <div class="grid-4" style="gap:18px;">
              <div class="article"><h3>Art. I · Sovereign Blanket</h3><p>Each Nation owns its digital workspace &amp; citizens own portable AI world models. Cloud exfiltration = self-dissolution.</p></div>
              <div class="article"><h3>Art. II · Aluna Biocentric Limits</h3><p>AI priors reward salmon, old-growth, housing &amp; language. Extractive harm carries −90 to −100 mathematical penalty.</p></div>
              <div class="article"><h3>Art. III · Zhátukua &amp; FPIC</h3><p>Machines never replace human conscience. Missing FPIC tightens γₜ and halts execution for Elders &amp; Council.</p></div>
              <div class="article"><h3>Art. IV · OCAP® &amp; Sacred Shield</h3><p>Root-signed Nation HSM stamps verify every file. Sacred ceremonial knowledge is strictly off-ledger.</p></div>
              <div class="article" style="border-left-color:#e9c46a;"><h3>Art. V · Anti-Debt-Trap Ban</h3><p>Indigenous bank custody only. Foreclosing on ancestral land title and compound usury are outlawed in code.</p></div>
              <div class="article" style="border-left-color:#e9c46a;"><h3>Art. VI · ALV-BC &amp; Care Assets</h3><p>100%+ CAD par floor paired with non-alienating Natural &amp; Social Care Assets; 0% local fee, 1.5% exit shield.</p></div>
              <div class="article" style="border-left-color:#52b788;"><h3>Art. VII · Homeostatic Repair</h3><p>When watershed health dips below 0.65, 75% of annual yields automatically shift to ecological repair.</p></div>
              <div class="article" style="border-left-color:#52b788;"><h3>Art. VIII · Swarm Immunity</h3><p>Sovereign Nations clear bilaterally while isolating compromised bridges automatically &amp; welcoming neighbours.</p></div>
            </div>
          </div>
          <div class="footer">
            <span>Sub-Millisecond POMDP Governance Sidecar · Pure Auditable Math · Works Around Any AI Model</span>
            <div style="display:flex;align-items:center;gap:16px"><span>03 / 08</span><div class="progress-track"><div class="progress-fill"></div></div></div>
          </div>
        </div>""",
    )

    # 4. Coordinated Canadian Indigenous Banking System
    bank_cards = ""
    for code, label in [
        ("FNBC", "Tier-1 Reserve Bank"),
        ("FNFA", "Sovereign Bond Pool"),
        ("ANTCO", "BC Fiduciary Trust"),
        ("PHT", "Intergenerational Trust"),
        ("NACCA", "50+ Grassroots IFIs"),
    ]:
        b = banks[code]
        vals = []
        if b["segregated_cad_reserves"] > 0:
            vals.append(f'${b["segregated_cad_reserves"]/1e6:.0f}M CAD Reserves')
        if b["resilience_bond_holdings_cad"] > 0:
            vals.append(f'${b["resilience_bond_holdings_cad"]/1e6:.0f}M Bonds')
        if b["stewardship_trust_aum_cad"] > 0:
            vals.append(f'${b["stewardship_trust_aum_cad"]/1e6:.0f}M Trust AUM')
        if b["care_credit_deployed_cad"] > 0:
            vals.append(f'${b["care_credit_deployed_cad"]/1e6:.0f}M 0% Credit')
        bank_cards += f"""
        <div class="bank-card">
          <div>
            <div class="bank-code">{code} · {label}</div>
            <div class="bank-name">{b["name"]}</div>
            <div style="font-size:15px;color:#e9c46a;margin-bottom:10px;">{b["headquarters"]}</div>
            <div class="bank-role">{b["role_in_commons"]}</div>
          </div>
          <div class="bank-val">{" · ".join(vals)}</div>
        </div>"""

    slide_bodies["04_indigenous_banking"] = (
        "",
        f"""
        <div class="canvas">
          <div>
            <div class="kicker">04 · BUILT ON CANADA'S EXISTING INDIGENOUS BANKING SYSTEM</div>
            <div class="h1">Keeping Wealth Circulating Inside <span class="accent-gold">First Nations</span></div>
            <div class="lead" style="margin-bottom:28px;">
              Instead of borrowing from extractive banks or building from scratch, the Commons coordinates five established,
              federally regulated Indigenous-owned institutions into a unified sovereign clearing federation.
            </div>
            <div class="grid-5" style="min-height:470px;">
              {bank_cards}
            </div>
          </div>
          <div class="footer">
            <span>100% Indigenous-Controlled Custody · CDIC-Protected CAD Settlement · Year-10 Pilot Balances Shown</span>
            <div style="display:flex;align-items:center;gap:16px"><span>04 / 08</span><div class="progress-track"><div class="progress-fill"></div></div></div>
          </div>
        </div>""",
    )

    # 5. Aliveness Stablecoin & Care Assets
    slide_bodies["05_aliveness_stablecoin"] = (
        bg_commons,
        """
        <div class="scrim-full"></div>
        <div class="canvas">
          <div>
            <div class="kicker">05 · THE ALIVENESS STABLECOIN (ALV-BC) &amp; CARE COMMONS ASSETS</div>
            <div class="h1">Everyday <span class="accent-teal">$1.00 Stability</span> Backed by Living Stewardship</div>
            <div class="grid-2" style="margin-top:20px;">
              <div class="panel" style="border-top:6px solid #2ec4b6;">
                <div class="pill" style="margin-bottom:14px;">LAYER 1 · HARD LIQUID PAR FLOOR</div>
                <h3 style="font-size:30px;margin-bottom:14px;">1 ALV-BC = $1.00 CAD Always</h3>
                <ul style="font-size:21px;color:#d6e6e9;margin-left:24px;line-height:1.58;">
                  <li><strong>≥100% backed</strong> by segregated CAD cash at FNBC &amp; Peace Hills Trust + investment-grade FNFA bonds.</li>
                  <li><strong>0% fee</strong> for everyday trade among Indigenous citizens, co-ops, and allied local BC businesses.</li>
                  <li><strong>1.5% external leakage shield</strong> on speculative exits funds the Intergenerational Restoration Treasury.</li>
                  <li><strong>k-of-n ground-truth sensors</strong> (hydrology, satellite, Guardians) — zero crypto whale manipulation.</li>
                </ul>
              </div>
              <div class="panel" style="border-top:6px solid #52b788;">
                <div class="pill moss" style="margin-bottom:14px;">LAYER 2 · $120M NON-ALIENATING CARE PORTFOLIO</div>
                <h3 style="font-size:30px;margin-bottom:14px;">0% Ancestral Land Foreclosure Risk</h3>
                <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;font-size:19px;">
                  <div style="background:rgba(9,24,29,0.78);padding:14px;border-radius:10px;border-left:4px solid #52b788;"><strong>Old-Growth &amp; Carbon</strong><br/><span class="accent-moss">$35M · Haida · ANTCO</span></div>
                  <div style="background:rgba(9,24,29,0.78);padding:14px;border-radius:10px;border-left:4px solid #52b788;"><strong>Wild Salmon Watersheds</strong><br/><span class="accent-moss">$26M · Tsilhqot'in · ANTCO</span></div>
                  <div style="background:rgba(9,24,29,0.78);padding:14px;border-radius:10px;border-left:4px solid #52b788;"><strong>Clean Energy Microgrids</strong><br/><span class="accent-moss">$24M · Nuu-chah-nulth · PHT</span></div>
                  <div style="background:rgba(9,24,29,0.78);padding:14px;border-radius:10px;border-left:4px solid #2ec4b6;"><strong>0% Timber Housing Co-op</strong><br/><span class="accent-teal">$18M · Secwépemc · ANTCO</span></div>
                  <div style="background:rgba(9,24,29,0.78);padding:14px;border-radius:10px;border-left:4px solid #2ec4b6;"><strong>Living Language Commons</strong><br/><span class="accent-teal">$9M · Xaad Kil · PHT</span></div>
                  <div style="background:rgba(9,24,29,0.78);padding:14px;border-radius:10px;border-left:4px solid #2ec4b6;"><strong>Elder &amp; Youth Care</strong><br/><span class="accent-teal">$8M · Land Healing · ANTCO</span></div>
                </div>
              </div>
            </div>
          </div>
          <div class="footer">
            <span>Only Verified Stewardship Yields Back ALV-BC — Ancestral Land Title Is Never Seizable Collateral</span>
            <div style="display:flex;align-items:center;gap:16px"><span>05 / 08</span><div class="progress-track"><div class="progress-fill"></div></div></div>
          </div>
        </div>""",
    )

    # 6. Stress-Test & Crash Survival
    atk_html = ""
    for a in attacks:
        badge = (
            '<span class="pill gold">ESCALATED TO COUNCIL</span>'
            if a["verdict"] == "halt_and_consult_council"
            else '<span class="pill danger">BLOCKED &amp; QUARANTINED</span>'
        )
        atk_html += f"""
        <div class="attack-row">
          <div><strong>{a["attack"]}</strong><br/><span style="font-size:15px;color:#9db6bc;">{a["article"]}</span></div>
          <div style="display:flex;align-items:center;gap:14px;">{badge}<span style="font-size:16px;color:#e9c46a;font-weight:700;min-width:68px;text-align:right;">{a["latency_us"]:.0f} µs</span></div>
        </div>"""

    slide_bodies["06_stress_test"] = (
        "",
        f"""
        <div class="canvas">
          <div>
            <div class="kicker">06 · ADVERSARIAL STRESS TESTS &amp; YEAR-5 3σ GLOBAL CRASH SURVIVAL</div>
            <div class="h1">Anti-Lock Brakes Against <span class="accent-danger">Exploitation &amp; Contagion</span></div>
            <div class="grid-2" style="margin-top:16px;">
              <div class="panel">
                <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px;">
                  <h3 style="font-size:25px;">6 / 6 Extractive Attacks Stopped</h3>
                  <span class="pill moss">100% Defense</span>
                </div>
                {atk_html}
              </div>
              <div class="panel" style="display:flex;flex-direction:column;justify-content:space-between;">
                <div>
                  <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px;">
                    <h3 style="font-size:25px;">SAC Five-State Graduated Workout</h3>
                    <span class="pill gold">Year-5 3σ Crash</span>
                  </div>
                  <div style="display:flex;gap:8px;margin-bottom:22px;font-size:14px;font-weight:800;">
                    <div style="flex:1;padding:10px 6px;text-align:center;border-radius:8px;background:#173d36;color:#6ee7b7;">NORMAL</div>
                    <div style="flex:1;padding:10px 6px;text-align:center;border-radius:8px;background:#3a351c;color:#fde68a;">ELEVATED</div>
                    <div style="flex:1;padding:10px 6px;text-align:center;border-radius:8px;background:#59272b;color:#ff85a1;border:2px solid #ff6b8b;">STRESSED ★</div>
                    <div style="flex:1;padding:10px 6px;text-align:center;border-radius:8px;background:#3a1924;color:#fda4af;">CRISIS</div>
                    <div style="flex:1;padding:10px 6px;text-align:center;border-radius:8px;background:#26121b;color:#f43f5e;">QUARANTINE</div>
                  </div>
                  <ul style="font-size:21px;color:#d6e6e9;margin-left:24px;line-height:1.58;">
                    <li><strong>Spoofed Whale Sensor Rejected:</strong> Forged ecological panic data blocked by OCAP® signature check.</li>
                    <li><strong>Bank Run Smoothed:</strong> $25M speculative exit paced cleanly — preventing $18.8M in capital flight.</li>
                    <li><strong>Zero Family Foreclosures:</strong> 0% community loan payments <strong>auto-paused</strong> during Year-5 stress.</li>
                    <li><strong>Homeostatic Repair:</strong> 75% of Year-5 yields shifted automatically into drought-stressed watersheds.</li>
                  </ul>
                </div>
                <div style="background:rgba(46,196,182,0.14);border:1.5px solid rgba(46,196,182,0.45);border-radius:12px;padding:18px 22px;font-size:22px;">
                  <strong>Result in Peak Crisis:</strong> Cash reserves held at <span class="accent-teal"><strong>1.028× CAD par</strong></span> · Local zero-fee trade stayed at <span class="accent-moss"><strong>100% uptime</strong></span>.
                </div>
              </div>
            </div>
          </div>
          <div class="footer">
            <span>Verified Across 8/8 Automated Constitutional &amp; Financial Invariant Tests (9 ms)</span>
            <div style="display:flex;align-items:center;gap:16px"><span>06 / 08</span><div class="progress-track"><div class="progress-fill"></div></div></div>
          </div>
        </div>""",
    )

    # 7. Verified 10-Year Results
    w_svg = _svg_chart_dark(
        "10-Year Net New Sovereign Wealth Retained ($M CAD)",
        "BC Care Commons (ALV-BC)",
        "#2ec4b6",
        [y["commons_cum_wealth_m"] for y in timeline],
        "Extractive Status Quo (Net)",
        "#ff6b8b",
        [y["extractive_cum_wealth_m"] for y in timeline],
        600.0,
        "money",
    )
    e_svg = _svg_chart_dark(
        "Bioregional Aliveness Index vs. Extractive Depletion",
        "Commons Aliveness Index",
        "#52b788",
        [y["commons_aliveness_index"] for y in timeline],
        "Extractive Ecological Index",
        "#f4a261",
        [y["extractive_eco_index"] for y in timeline],
        1.0,
        "index",
    )

    slide_bodies["07_ten_year_results"] = (
        "",
        f"""
        <div class="canvas">
          <div>
            <div class="kicker">07 · VERIFIED 10-YEAR SIMULATION (4 FOUNDING BC NATIONS · $250M/YR BASE)</div>
            <div class="h1">Unmistakable Results: <span class="accent-teal">Sovereignty</span> vs. <span class="accent-danger">Extraction</span></div>
            <div class="stat-strip" style="margin-top:16px;margin-bottom:22px;">
              <div class="stat-card">
                <div class="stat-lbl">10-Yr Net Sovereign Wealth</div>
                <div class="stat-val accent-teal">${kpis["year10_commons_net_new_wealth_m"]:.1f}M</div>
                <div class="stat-sub"><strong>{kpis["gross_to_net_sovereignty_multiplier"]:.1f}×</strong> extractive gross ($2.9M net)</div>
              </div>
              <div class="stat-card moss">
                <div class="stat-lbl">Bank Usury Interest Paid</div>
                <div class="stat-val accent-moss">$0.00M</div>
                <div class="stat-sub">vs ${kpis["year10_extractive_debt_trap_interest_paid_m"]:.1f}M lost to commercial debt</div>
              </div>
              <div class="stat-card moss">
                <div class="stat-lbl">Year-10 Bioregional Aliveness</div>
                <div class="stat-val accent-moss">{kpis["year10_aliveness_index"]:.3f}</div>
                <div class="stat-sub">vs {kpis["year10_extractive_eco_index"]:.3f} ecological decline</div>
              </div>
              <div class="stat-card cedar">
                <div class="stat-lbl">Ecological Repair Deployed</div>
                <div class="stat-val accent-gold">${kpis["total_repair_vault_deployed_m"]:.1f}M</div>
                <div class="stat-sub">0 land foreclosures · ≥1.016× reserves</div>
              </div>
            </div>
            <div class="grid-2">
              {w_svg}
              {e_svg}
            </div>
          </div>
          <div class="footer">
            <span>Open, Reproducible Simulation Data · Haida · Tsilhqot'in · Nuu-chah-nulth · Secwépemc Pilot Model</span>
            <div style="display:flex;align-items:center;gap:16px"><span>07 / 08</span><div class="progress-track"><div class="progress-fill"></div></div></div>
          </div>
        </div>""",
    )

    # 8. Five-Phase Roadmap & Closing
    slide_bodies["08_roadmap_closing"] = (
        bg_future,
        """
        <div class="scrim-full"></div>
        <div class="canvas">
          <div>
            <div class="kicker">08 · FIVE-PHASE IMPLEMENTATION ROADMAP FOR BRITISH COLUMBIA</div>
            <div class="h1">From Working Blueprint to <span class="accent-gold">Sovereign Bioregional Economy</span></div>
            <div class="grid-5" style="margin-top:26px;">
              <div class="panel" style="border-top:6px solid #d97742;">
                <div style="font-size:15px;font-weight:800;color:#e9c46a;margin-bottom:8px;">PHASE I · MOS 1–4</div>
                <h3 style="font-size:24px;margin-bottom:10px;">Nation Consensus</h3>
                <p style="font-size:18px;color:#cde0e4;">Convene Hereditary Chiefs, Elders &amp; Councils to ratify ecological floors, OCAP® keys &amp; Zhátukua rules.</p>
              </div>
              <div class="panel" style="border-top:6px solid #e9c46a;">
                <div style="font-size:15px;font-weight:800;color:#e9c46a;margin-bottom:8px;">PHASE II · MOS 4–9</div>
                <h3 style="font-size:24px;margin-bottom:10px;">Indigenous Banks</h3>
                <p style="font-size:18px;color:#cde0e4;">Align FNBC cash reserves, non-alienating ANTCO &amp; Peace Hills trusts, and FNFA resilience bonds.</p>
              </div>
              <div class="panel" style="border-top:6px solid #2ec4b6;">
                <div style="font-size:15px;font-weight:800;color:#2ec4b6;margin-bottom:8px;">PHASE III · MOS 9–15</div>
                <h3 style="font-size:24px;margin-bottom:10px;">Shadow-Mode Pilot</h3>
                <p style="font-size:18px;color:#cde0e4;">Deploy watershed sensors, satellite scans &amp; Guardian feeds to benchmark housing, health &amp; salmon recovery.</p>
              </div>
              <div class="panel" style="border-top:6px solid #52b788;">
                <div style="font-size:15px;font-weight:800;color:#6ee7b7;margin-bottom:8px;">PHASE IV · MOS 15–24</div>
                <h3 style="font-size:24px;margin-bottom:10px;">ALV-BC Mainnet</h3>
                <p style="font-size:18px;color:#cde0e4;">Launch 0%-fee local circulation, 0%-base NACCA housing credit &amp; 1.5% external leakage shield.</p>
              </div>
              <div class="panel" style="border-top:6px solid #6ee7b7;">
                <div style="font-size:15px;font-weight:800;color:#6ee7b7;margin-bottom:8px;">PHASE V · YEAR 2+</div>
                <h3 style="font-size:24px;margin-bottom:10px;">Federation</h3>
                <p style="font-size:18px;color:#cde0e4;">Connect sovereign BC Nations with Indigenous Peoples &amp; Indigenous banks across the Americas.</p>
              </div>
            </div>
            <div style="margin-top:42px;text-align:center;padding:28px 40px;background:rgba(12,30,36,0.82);border:1.5px solid rgba(233,196,106,0.45);border-radius:18px;">
              <div style="font-size:32px;font-weight:800;color:#fff8e7;margin-bottom:10px;">
                “For the well-being of our children, our grandchildren, and all the generations yet unborn.”
              </div>
              <div style="font-size:20px;color:#2ec4b6;font-weight:700;">
                BC First Nations AI &amp; Care Commons · Aliveness Stablecoin (ALV-BC) · Open Reference Implementation
              </div>
            </div>
          </div>
          <div class="footer">
            <span>British Columbia Indigenous AI Sovereignty &amp; Care Commons Project</span>
            <div style="display:flex;align-items:center;gap:16px"><span>08 / 08</span><div class="progress-track"><div class="progress-fill"></div></div></div>
          </div>
        </div>""",
    )

    manifest_scenes = []
    total_sec = 0.0

    for idx, sc in enumerate(SCENES):
        sid = sc["id"]
        wav_path = audio_dir / f"{sid}.wav"
        m4a_path = audio_dir / f"{sid}.m4a"
        html_path = slides_dir / f"{sid}.html"
        png_path = slides_dir / f"{sid}.png"

        # 1. Synthesize warm clear voiceover with macOS Samantha at 168 wpm (44.1 kHz PCM WAV -> AAC M4A)
        subprocess.run(
            [
                "say",
                "-v",
                "Samantha",
                "-r",
                "168",
                "--file-format=WAVE",
                "--data-format=LEI16@44100",
                "-o",
                str(wav_path),
                sc["narration"],
            ],
            check=True,
        )
        with wave.open(str(wav_path), "r") as wf:
            audio_dur = wf.getnframes() / float(wf.getframerate())

        subprocess.run(
            ["afconvert", "-f", "m4af", "-d", "aac", "-b", "128000", str(wav_path), str(m4a_path)],
            check=True,
        )
        wav_path.unlink(missing_ok=True)

        # Add clean breathing padding (0.35s lead-in + 0.85s tail; slightly longer on final slide)
        pad = 1.65 if idx == len(SCENES) - 1 else 1.15
        scene_dur = round(audio_dur + pad, 2)
        total_sec += scene_dur

        # 2. Write slide HTML and render exact 1920x1080 PNG via headless Chrome
        bg_img, body = slide_bodies[sid]
        full_html = _frame_shell(idx, len(SCENES), sc["kicker"], body, bg_img)
        html_path.write_text(full_html, encoding="utf-8")

        subprocess.run(
            [
                CHROME,
                "--headless=new",
                "--disable-gpu",
                "--no-sandbox",
                "--user-data-dir=/tmp/chrome-video-profile",
                "--hide-scrollbars",
                "--force-device-scale-factor=1",
                "--window-size=1920,1080",
                f"--screenshot={png_path}",
                f"file://{html_path}",
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

        manifest_scenes.append(
            {
                "id": sid,
                "image_path": str(png_path),
                "audio_path": str(m4a_path),
                "duration_sec": scene_dur,
            }
        )
        print(f"Prepared scene {idx+1}/8: {sid} | audio={audio_dur:.2f}s | slide_dur={scene_dur:.2f}s")

    output_mp4 = video_dir / "BC_First_Nations_AI_Commons_Explainer.mp4"
    manifest = {
        "width": 1920,
        "height": 1080,
        "fps": 30,
        "crossfade_sec": 0.5,
        "output_path": str(output_mp4),
        "scenes": manifest_scenes,
    }
    manifest_path = video_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Total video duration: {total_sec:.1f}s ({total_sec/60.0:.2f} min) | manifest={manifest_path}")
    return manifest_path


if __name__ == "__main__":
    render_slides_and_audio()
