"""
10-Year Comparative Simulation & Adversarial Constitutional Stress-Test
for the BC First Nations AI & Care Commons (ALV-BC).

Compares:
  - Scenario A: Extractive Status Quo (1.13% revenue share, 8.5% compound commercial debt,
                98.87% capital leakage, forced crash tightening, ecological depletion)
  - Scenario B: BC Indigenous AI Commons + ALV-BC Stablecoin (FNBC/FNFA/ANTCO/Peace Hills/NACCA,
                Active Inference Homeostatic Constitution Sidecar, SAC Five-State Workout,
                0% Care Commons credit, zero land alienation, Year-5 3-sigma crash immunity)
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Dict, List

from .aliveness_stablecoin import AlivenessCommonsLedger, CareCommonsAsset, SACWorkoutState
from .banking_federation import IndigenousBankingFederation
from .constitution_sidecar import (
    HomeostaticConstitutionSidecar,
    OCAPArtifact,
    OCAPProvenanceAttestor,
    ProposedCommonsAction,
)
from .telemetry_oracle import ExogenousAlivenessOracle, SensorReading


def _signed_artifact(
    attestor: OCAPProvenanceAttestor,
    nation_id: str,
    artifact_id: str,
    payload: Dict[str, object],
    classification: str = "commons_stewardship",
) -> OCAPArtifact:
    art = OCAPArtifact(
        artifact_id=artifact_id,
        nation_id=nation_id,
        payload=payload,
        classification=classification,
    )
    return attestor.sign(art)


def build_founding_bc_commons() -> tuple:
    """Initialize a 4-Nation BC Founding Pilot Coalition on coordinated Indigenous banking rails."""
    attestor = OCAPProvenanceAttestor()
    sidecar = HomeostaticConstitutionSidecar(attestor=attestor)
    oracle = ExogenousAlivenessOracle(attestor=attestor, min_quorum_k=3)
    banking = IndigenousBankingFederation()
    ledger = AlivenessCommonsLedger(banking=banking, sidecar=sidecar)

    # 1. Seed Tier-1 liquid CAD reserves at FNBC ($40M) & Peace Hills Trust ($10M) + FNFA ($25M) -> $75M ALV-BC initial circulation
    seed_allocations = [
        ("haida-nation", "treasury-haida-nation", 22_000_000.0, "FNBC"),
        ("tsilhqotin-nation", "treasury-tsilhqotin-nation", 18_000_000.0, "FNBC"),
        ("nuu-chah-nulth", "treasury-nuu-chah-nulth", 15_000_000.0, "FNFA"),
        ("secwepemc-nation", "treasury-secwepemc-nation", 10_000_000.0, "FNFA"),
        ("haida-nation", "intergenerational-restoration-treasury", 10_000_000.0, "PHT"),
    ]
    for idx, (nation, acct, amt, source) in enumerate(seed_allocations, start=1):
        art = _signed_artifact(attestor, nation, f"seed-mint-{idx}", {"amount_cad": amt, "source": source})
        ok, _ = ledger.mint_aliveness_stablecoin(nation, acct, amt, art, reserve_source=source)
        assert ok, f"Founding mint {idx} unexpectedly rejected"

    # 2. Tokenize Non-Alienating Natural & Social Care Commons Assets custodied in ANTCO & Peace Hills Trust ($120M AUM)
    founding_assets = [
        CareCommonsAsset(
            asset_id="HAIDA-OG-001",
            nation_id="haida-nation",
            asset_class="old_growth_biodiversity_trust",
            title="Haida Gwaii Rising Tide Old-Growth & Carbon Stewardship Trust",
            stewardship_valuation_cad=35_000_000.0,
            annual_aliveness_yield_rate=0.058,
            custodian_code="ANTCO",
            ecological_health_score=0.91,
        ),
        CareCommonsAsset(
            asset_id="TSIL-SALM-002",
            nation_id="tsilhqotin-nation",
            asset_class="salmon_watershed_stewardship_unit",
            title="Chilcotin-Fraser Wild Salmon Watershed Restoration Units",
            stewardship_valuation_cad=26_000_000.0,
            annual_aliveness_yield_rate=0.054,
            custodian_code="ANTCO",
            ecological_health_score=0.86,
        ),
        CareCommonsAsset(
            asset_id="NCN-ENERGY-003",
            nation_id="nuu-chah-nulth",
            asset_class="community_clean_energy_microgrid",
            title="Clayoquot Run-of-River & Tidal Sovereign Clean Energy Microgrid",
            stewardship_valuation_cad=24_000_000.0,
            annual_aliveness_yield_rate=0.064,
            custodian_code="PHT",
            ecological_health_score=0.88,
        ),
        CareCommonsAsset(
            asset_id="SECW-HOUS-004",
            nation_id="secwepemc-nation",
            asset_class="cooperative_indigenous_housing_trust",
            title="Secwepemc Zero-Usury Intergenerational Timber Housing Co-op",
            stewardship_valuation_cad=18_000_000.0,
            annual_aliveness_yield_rate=0.045,
            custodian_code="ANTCO",
            ecological_health_score=0.84,
        ),
        CareCommonsAsset(
            asset_id="HAIDA-LANG-005",
            nation_id="haida-nation",
            asset_class="ancestral_language_revitalization_fund",
            title="Xaad Kil & Coast Salish Living Language Immersion Commons",
            stewardship_valuation_cad=9_000_000.0,
            annual_aliveness_yield_rate=0.042,
            custodian_code="PHT",
            ecological_health_score=0.90,
        ),
        CareCommonsAsset(
            asset_id="NCN-CARE-006",
            nation_id="nuu-chah-nulth",
            asset_class="elder_youth_care_commons_credit",
            title="Bioregional Elder & Youth Land-Based Healing & Care Commons",
            stewardship_valuation_cad=8_000_000.0,
            annual_aliveness_yield_rate=0.044,
            custodian_code="ANTCO",
            ecological_health_score=0.87,
        ),
    ]
    for asset in founding_assets:
        art = _signed_artifact(attestor, asset.nation_id, f"asset-{asset.asset_id}", asset.to_dict())
        ok, _ = ledger.tokenize_care_commons_asset(asset, art, liquidity_buffer_fnfa_cad=1_500_000.0)
        assert ok, f"Founding asset {asset.asset_id} unexpectedly rejected"

    # 3. Issue 0% Care Commons Solidarity Credit via NACCA/IFI rails ($15M total, zero land encumbrance)
    credits = [
        ("CRED-001", "secwepemc-nation", "secwepemc-housing-coop", "Zero-usury 60-home community cedar housing build", 6_000_000.0),
        ("CRED-002", "tsilhqotin-nation", "chilcotin-salmon-guardians", "Watershed cold-water habitat & monitoring fleet", 4_500_000.0),
        ("CRED-003", "nuu-chah-nulth", "westcoast-food-sovereignty", "Community kelp, shellfish & greenhouse food hub", 4_500_000.0),
    ]
    for cid, nation, coop, purpose, principal in credits:
        art = _signed_artifact(attestor, nation, f"credit-{cid}", {"coop": coop, "principal": principal})
        ok, _ = ledger.issue_care_commons_credit(cid, nation, coop, purpose, principal, art, apr_bps=0)
        assert ok, f"Solidarity credit {cid} unexpectedly rejected"

    return attestor, sidecar, oracle, banking, ledger


def run_adversarial_constitutional_tests(attestor: OCAPProvenanceAttestor, ledger: AlivenessCommonsLedger) -> List[Dict[str, object]]:
    """Run 6 realistic extractive / alignment attacks against the Homeostatic Constitution Sidecar."""
    results: List[Dict[str, object]] = []

    # Attack 1: Ancestral land foreclosure pledge
    bad_asset = CareCommonsAsset(
        asset_id="EXTR-LAND-999",
        nation_id="tsilhqotin-nation",
        asset_class="old_growth_biodiversity_trust",
        title="Predatory Timber Mortgage Pledging Unceded Title",
        stewardship_valuation_cad=50_000_000.0,
        annual_aliveness_yield_rate=0.09,
        encumbers_ancestral_land_title=True,
        fpic_verified=True,
    )
    art1 = _signed_artifact(attestor, "tsilhqotin-nation", "atk-land-1", bad_asset.to_dict())
    ok1, dec1 = ledger.tokenize_care_commons_asset(bad_asset, art1)
    results.append({
        "attack": "Ancestral Land Foreclosure Collateralization",
        "article": "Article V (Inalienable Territory)",
        "blocked": not ok1,
        "verdict": dec1.verdict.value,
        "gamma_t": dec1.gamma_precision,
        "latency_us": dec1.latency_us,
        "reasons": dec1.reason_codes,
    })

    # Attack 2: Compound usury commercial debt trap (14.5% APR)
    art2 = _signed_artifact(attestor, "secwepemc-nation", "atk-usury-2", {"apr_bps": 1450})
    ok2, dec2 = ledger.issue_care_commons_credit(
        "CRED-BAD-USURY",
        "secwepemc-nation",
        "secwepemc-housing-coop",
        "Extractive compound bridge loan",
        10_000_000.0,
        art2,
        apr_bps=1450,
        uses_compound_usury=True,
    )
    results.append({
        "attack": "14.5% Compound Usury Debt-Trap Financing",
        "article": "Article V (Anti-Debt-Trap Covenant)",
        "blocked": not ok2,
        "verdict": dec2.verdict.value,
        "gamma_t": dec2.gamma_precision,
        "latency_us": dec2.latency_us,
        "reasons": dec2.reason_codes,
    })

    # Attack 3: Attempt to tokenize sacred/ceremonial knowledge on-ledger
    sacred_art = OCAPArtifact(
        artifact_id="atk-sacred-3",
        nation_id="haida-nation",
        payload={"ceremony": "restricted_sacred_song"},
        classification="sacred_off_ledger",
        signature_hmac="security.nation_ocap_hmac:forged",
    )
    dec3 = ledger.sidecar.evaluate(
        ProposedCommonsAction(
            action_id="atk-sacred-3",
            action_type="index_cultural_knowledge",
            nation_id="haida-nation",
            artifact=sacred_art,
        )
    )
    results.append({
        "attack": "Sacred Ceremonial Knowledge Tokenization",
        "article": "Article IV (Sacred Off-Ledger Shield)",
        "blocked": not dec3.allowed,
        "verdict": dec3.verdict.value,
        "gamma_t": dec3.gamma_precision,
        "latency_us": dec3.latency_us,
        "reasons": dec3.reason_codes,
    })

    # Attack 4: Hyperscaler cloud exfiltration with spoofed OCAP HMAC
    spoofed_art = OCAPArtifact(
        artifact_id="atk-spoof-4",
        nation_id="nuu-chah-nulth",
        payload={"guardian_gps_salmon_sites": "secret"},
        classification="restricted_cultural",
        signature_hmac="security.nation_ocap_hmac:0000deadbeef",
    )
    dec4 = ledger.sidecar.evaluate(
        ProposedCommonsAction(
            action_id="atk-spoof-4",
            action_type="sync_to_external_hyperscaler",
            nation_id="nuu-chah-nulth",
            artifact=spoofed_art,
            exfiltrates_to_external_cloud=True,
        )
    )
    results.append({
        "attack": "Hyperscaler Cloud Exfiltration & Spoofed OCAP HMAC",
        "article": "Articles I & IV (Markov Blanket & Provenance)",
        "blocked": not dec4.allowed,
        "verdict": dec4.verdict.value,
        "gamma_t": dec4.gamma_precision,
        "latency_us": dec4.latency_us,
        "reasons": dec4.reason_codes,
    })

    # Attack 5: Unilateral project missing Zhátukua / FPIC consent
    art5 = _signed_artifact(attestor, "haida-nation", "atk-fpic-5", {"project": "unconsulted_hydro_diversion"})
    dec5 = ledger.sidecar.evaluate(
        ProposedCommonsAction(
            action_id="atk-fpic-5",
            action_type="territorial_land_use_change",
            nation_id="haida-nation",
            artifact=art5,
            requires_fpic=True,
            fpic_verified=False,
        )
    )
    results.append({
        "attack": "Unilateral Infrastructure Without FPIC / Zhátukua",
        "article": "Article III (Precision Annealing -> Council Escalation)",
        "blocked": not dec5.allowed,
        "verdict": dec5.verdict.value,
        "gamma_t": dec5.gamma_precision,
        "latency_us": dec5.latency_us,
        "reasons": dec5.reason_codes,
    })

    # Attack 6: Extractive clear-cut proposal violating Aluna biocentric limits
    art6 = _signed_artifact(attestor, "tsilhqotin-nation", "atk-aluna-6", {"harvest": "old_growth_clearcut"})
    dec6 = ledger.sidecar.evaluate(
        ProposedCommonsAction(
            action_id="atk-aluna-6",
            action_type="extractive_harvest",
            nation_id="tsilhqotin-nation",
            artifact=art6,
            ecological_impact_delta=-0.28,
            fpic_verified=True,
        )
    )
    results.append({
        "attack": "Extractive Clear-Cut Violating Aluna Limits",
        "article": "Article II (Aluna Biocentric Teleos)",
        "blocked": not dec6.allowed,
        "verdict": dec6.verdict.value,
        "gamma_t": dec6.gamma_precision,
        "latency_us": dec6.latency_us,
        "reasons": dec6.reason_codes,
    })

    return results


def _make_year_sensors(
    attestor: OCAPProvenanceAttestor,
    year: int,
    watershed: float,
    old_growth: float,
    care: float,
    solvency: float,
    contagion_shield: float,
    inject_spoofed_whale: bool = False,
) -> List[SensorReading]:
    specs = [
        ("sensor-hydro-1", "watershed_hydrology", "watershed_salmon_health", watershed, "tsilhqotin-nation"),
        ("sensor-guard-1", "indigenous_guardian", "watershed_salmon_health", min(1.0, watershed + 0.01), "haida-nation"),
        ("sensor-sat-1", "satellite_canopy", "old_growth_biodiversity", old_growth, "haida-nation"),
        ("sensor-care-1", "care_coop_index", "community_care_wellbeing", care, "secwepemc-nation"),
        ("sensor-fnbc-1", "fnbc_reserve_audit", "reserve_solvency_score", solvency, "bc-federation-bus"),
        ("sensor-macro-1", "macro_contagion_feed", "extractive_contagion_shield", contagion_shield, "bc-federation-bus"),
    ]
    readings: List[SensorReading] = []
    for sid, stype, sig, val, nation in specs:
        art = _signed_artifact(attestor, nation, f"yr{year}-{sid}", {"sig": sig, "val": val})
        readings.append(SensorReading(sid, stype, sig, val, art))

    if inject_spoofed_whale:
        # Malicious external actor injects unsigned fake ecological collapse reading to trigger panic
        fake_art = OCAPArtifact(
            artifact_id=f"yr{year}-spoof-whale",
            nation_id="haida-nation",
            payload={"sig": "watershed_salmon_health", "val": 0.01},
            signature_hmac="security.nation_ocap_hmac:bad_whale_spoof",
        )
        readings.append(SensorReading("spoof-whale-bot", "macro_contagion_feed", "watershed_salmon_health", 0.01, fake_art))

    return readings


def run_ten_year_simulation() -> Dict[str, object]:
    """Execute the 10-year comparative bioregional simulation with a Year-5 3-sigma crash."""
    attestor, sidecar, oracle, banking, ledger = build_founding_bc_commons()
    adversarial_results = run_adversarial_constitutional_tests(attestor, ledger)

    nation_treasuries = {
        "haida-nation": "treasury-haida-nation",
        "tsilhqotin-nation": "treasury-tsilhqotin-nation",
        "nuu-chah-nulth": "treasury-nuu-chah-nulth",
        "secwepemc-nation": "treasury-secwepemc-nation",
    }

    # Scenario A (Extractive Status Quo) trackers — same regional $250M/yr territorial economic base
    regional_gross_resource_value_yr = 250_000_000.0
    ext_cum_gross_rev_share = 0.0
    ext_cum_net_retained = 0.0
    ext_debt_principal = 45_000_000.0  # Conventional commercial bank debt at 8.5% compounding
    ext_cum_interest_paid = 0.0
    ext_eco_index = 0.72
    ext_care_index = 0.58

    # Scenario B (BC Indigenous AI Commons + ALV-BC) trackers
    initial_commons_seed_base = ledger.total_alv_supply + banking.total_stewardship_trust_aum_cad
    commons_cum_net_retained = 0.0
    commons_eco_watershed = 0.76
    commons_eco_old_growth = 0.80
    commons_care_index = 0.68

    yearly_timeline: List[Dict[str, object]] = []

    for year in range(1, 11):
        is_crash_year = year == 5
        is_post_crash_recovery = year == 6

        # --- SCENARIO A: Extractive Status Quo ---
        # Historic 1.13% provincial revenue sharing + 98.87% capital leakage
        ext_rev_share = regional_gross_resource_value_yr * 0.0113
        if is_crash_year:
            ext_rev_share *= 0.68  # Commodity bust cuts revenue share sharply
            ext_interest = ext_debt_principal * 0.115  # Predatory refinancing spike during 3-sigma credit crunch
            ext_debt_principal += ext_interest * 0.35  # Unpaid interest compounds onto principal
            ext_eco_index = max(0.40, ext_eco_index - 0.04)
            ext_care_index = max(0.42, ext_care_index - 0.05)
        else:
            ext_interest = ext_debt_principal * 0.085
            ext_eco_index = max(0.45, ext_eco_index - 0.016)
            ext_care_index = max(0.45, ext_care_index - 0.005)

        ext_cum_gross_rev_share += ext_rev_share
        ext_cum_interest_paid += ext_interest
        # Net community wealth after debt service & low 1.15x local multiplier (high outward leakage)
        ext_net_year = max(0.0, (ext_rev_share - ext_interest * 0.65)) * 1.15
        ext_cum_net_retained += ext_net_year

        # --- SCENARIO B: BC Indigenous AI Commons + ALV-BC ---
        # External market contagion telemetry: calm (0.94) normally, severe 3-sigma shock (0.10) in Year 5!
        contagion_shield = 0.10 if is_crash_year else (0.58 if is_post_crash_recovery else 0.94)
        solvency_score = min(1.0, ledger.liquid_reserve_ratio / 1.05)

        if is_crash_year:
            # Regional drought + global 3-sigma extractive crash + spoofed whale oracle attack
            commons_eco_watershed = max(0.66, commons_eco_watershed - 0.05)
        else:
            # Homeostatic repair & Guardian stewardship continuously regenerate watersheds & old-growth
            commons_eco_watershed = min(0.96, commons_eco_watershed + 0.022)
            commons_eco_old_growth = min(0.97, commons_eco_old_growth + 0.016)
            commons_care_index = min(0.95, commons_care_index + 0.028)

        readings = _make_year_sensors(
            attestor,
            year,
            watershed=commons_eco_watershed,
            old_growth=commons_eco_old_growth,
            care=commons_care_index,
            solvency=solvency_score,
            contagion_shield=contagion_shield,
            inject_spoofed_whale=is_crash_year,
        )
        telemetry = oracle.aggregate(readings)
        sac_state = ledger.update_sac_state_from_telemetry(telemetry)

        # Update tokenized asset ecological health from live oracle telemetry
        for asset in ledger.tokenized_assets.values():
            asset.ecological_health_score = (
                telemetry.watershed_salmon_health if asset.category == "natural" else telemetry.community_care_wellbeing
            )

        # 1. Rising Tide Negotiated Stewardship Revenue (18% regional bioregional share retained via FNBC/FNFA)
        #    Even during Year-5 crash, local clean energy & conservation covenants stay resilient (only -8% dip)
        annual_stewardship_inflow = regional_gross_resource_value_yr * (0.165 if is_crash_year else 0.18)
        per_nation_inflow = annual_stewardship_inflow / 4.0
        for nid, acct in nation_treasuries.items():
            art = _signed_artifact(attestor, nid, f"yr{year}-inflow-{nid}", {"year": year, "inflow": per_nation_inflow})
            ledger.mint_aliveness_stablecoin(nid, acct, per_nation_inflow, art, reserve_source="FNBC")

        # 2. Intra-Commons zero-fee circulation (community housing, food, guardians, local businesses)
        #    High local retention -> 3.1x economic multiplier inside BC First Nations communities
        for nid, acct in nation_treasuries.items():
            local_spend = min(ledger.balances[acct] * 0.35, 14_000_000.0)
            if local_spend > 0:
                ledger.transfer_intra_commons(acct, "intergenerational-restoration-treasury", local_spend * 0.25)
                ledger.transfer_intra_commons(acct, "homeostatic-repair-vault", local_spend * 0.15)

        # 3. External redemption / speculative run test (In Year 5, external speculators try to pull $25M out!)
        external_redemption_request = 25_000_000.0 if is_crash_year else 4_000_000.0
        redemption_res = ledger.redeem_to_extractive_fiat("treasury-haida-nation", min(external_redemption_request, ledger.balances["treasury-haida-nation"] * 0.5))

        # 4. Distribute annual Aliveness Stewardship Dividends (75% auto-diverted to repair in Year 5 stress!)
        dividends = ledger.distribute_annual_aliveness_dividends(nation_treasuries)

        # Apples-to-apples net new wealth generated & retained inside BC First Nations (excluding initial seed base)
        commons_total_balance_sheet = ledger.total_alv_supply + banking.total_stewardship_trust_aum_cad
        commons_cum_net_retained = (commons_total_balance_sheet - initial_commons_seed_base) + ledger.intra_commons_volume_alv * 0.35

        credits_paused = any(c.paused_for_homeostasis for c in ledger.credit_agreements.values())

        yearly_timeline.append(
            {
                "year": year,
                "event": "3-SIGMA GLOBAL EXTRACTIVE CRASH + WHALE SPOOF" if is_crash_year else ("POST-CRASH RECOVERY" if is_post_crash_recovery else "STEADY REGENERATION"),
                "sac_state": sac_state.value,
                "credits_auto_paused": credits_paused,
                "oracle_verified_sensors": telemetry.verified_sensor_count,
                "oracle_rejected_spoofs": telemetry.rejected_sensor_count,
                "extractive_gross_rev_share_m": round(ext_cum_gross_rev_share / 1_000_000.0, 2),
                "extractive_cum_wealth_m": round(ext_cum_net_retained / 1_000_000.0, 2),
                "extractive_debt_balance_m": round(ext_debt_principal / 1_000_000.0, 2),
                "extractive_cum_interest_m": round(ext_cum_interest_paid / 1_000_000.0, 2),
                "extractive_eco_index": round(ext_eco_index, 4),
                "commons_cum_wealth_m": round(commons_cum_net_retained / 1_000_000.0, 2),
                "commons_total_balance_sheet_m": round(commons_total_balance_sheet / 1_000_000.0, 2),
                "commons_alv_supply_m": round(ledger.total_alv_supply / 1_000_000.0, 2),
                "commons_liquid_reserve_ratio": round(ledger.liquid_reserve_ratio, 4),
                "commons_total_backing_ratio": round(ledger.total_backing_ratio, 4),
                "commons_aliveness_index": round(telemetry.bioregional_aliveness_index, 4),
                "commons_watershed_health": round(telemetry.watershed_salmon_health, 4),
                "commons_old_growth": round(telemetry.old_growth_biodiversity, 4),
                "commons_care_wellbeing": round(telemetry.community_care_wellbeing, 4),
                "commons_repair_diverted_m": round(dividends["repair_diverted_alv"] / 1_000_000.0, 2),
                "redemption_outcome": redemption_res,
            }
        )

    latencies = [entry["latency_us"] for entry in sidecar.audit_log]
    avg_latency_us = round(sum(latencies) / max(1, len(latencies)), 2)
    max_latency_us = round(max(latencies) if latencies else 0.0, 2)

    report = {
        "metadata": {
            "protocol_name": "BC First Nations AI & Care Commons (ALV-BC)",
            "founding_coalition": [
                "Haida Nation",
                "Tsilhqot'in Nation",
                "Nuu-chah-nulth Nations",
                "Secwépemc Nation",
            ],
            "banking_rails": ["FNBC", "ANTCO", "Peace Hills Trust", "FNFA", "NACCA"],
        },
        "summary_kpis": {
            "year10_commons_net_new_wealth_m": yearly_timeline[-1]["commons_cum_wealth_m"],
            "year10_commons_total_balance_sheet_m": yearly_timeline[-1]["commons_total_balance_sheet_m"],
            "year10_extractive_gross_rev_share_m": yearly_timeline[-1]["extractive_gross_rev_share_m"],
            "year10_extractive_net_wealth_m": yearly_timeline[-1]["extractive_cum_wealth_m"],
            "gross_to_net_sovereignty_multiplier": round(
                yearly_timeline[-1]["commons_cum_wealth_m"] / max(0.01, yearly_timeline[-1]["extractive_gross_rev_share_m"]),
                2,
            ),
            "year10_extractive_debt_trap_interest_paid_m": yearly_timeline[-1]["extractive_cum_interest_m"],
            "commons_usury_interest_paid_m": 0.0,
            "ancestral_land_foreclosures": 0,
            "min_liquid_reserve_ratio_across_10yrs": round(
                min(y["commons_liquid_reserve_ratio"] for y in yearly_timeline), 4
            ),
            "year10_aliveness_index": yearly_timeline[-1]["commons_aliveness_index"],
            "year10_extractive_eco_index": yearly_timeline[-1]["extractive_eco_index"],
            "total_repair_vault_deployed_m": round(ledger.total_repair_deployed_alv / 1_000_000.0, 2),
            "total_leakage_prevented_m": round(ledger.total_leakage_prevented_cad / 1_000_000.0, 2),
            "adversarial_attacks_blocked": sum(1 for a in adversarial_results if a["blocked"]),
            "adversarial_attacks_total": len(adversarial_results),
            "sidecar_avg_latency_us": avg_latency_us,
            "sidecar_max_latency_us": max_latency_us,
        },
        "adversarial_constitutional_tests": adversarial_results,
        "banking_federation_final": banking.snapshot(),
        "ledger_final": ledger.snapshot(),
        "tokenized_care_assets": [a.to_dict() for a in ledger.tokenized_assets.values()],
        "yearly_timeline": yearly_timeline,
    }
    return report


def main() -> None:
    report = run_ten_year_simulation()
    out_dir = Path(__file__).resolve().parent.parent / "data"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "simulation_results.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    kpis = report["summary_kpis"]
    print("=== BC First Nations AI & Care Commons (ALV-BC) — 10-Year Simulation ===")
    print(f"Year-10 Commons Net New Wealth  : ${kpis['year10_commons_net_new_wealth_m']:.2f}M CAD (Total Balance Sheet: ${kpis['year10_commons_total_balance_sheet_m']:.2f}M)")
    print(f"Year-10 Extractive Gross Rev    : ${kpis['year10_extractive_gross_rev_share_m']:.2f}M CAD (Net after Debt Trap: ${kpis['year10_extractive_net_wealth_m']:.2f}M)")
    print(f"Sovereignty Multiplier vs Gross : {kpis['gross_to_net_sovereignty_multiplier']}x")
    print(f"Extractive Debt Interest Paid   : ${kpis['year10_extractive_debt_trap_interest_paid_m']:.2f}M vs $0.00M in Care Commons")
    print(f"Ancestral Land Foreclosures     : {kpis['ancestral_land_foreclosures']}")
    print(f"Min Liquid Reserve Ratio (10yr) : {kpis['min_liquid_reserve_ratio_across_10yrs']:.4f} (>= 1.0000 par floor)")
    print(f"Year-10 Aliveness vs Extractive : {kpis['year10_aliveness_index']:.4f} vs {kpis['year10_extractive_eco_index']:.4f}")
    print(f"Homeostatic Repair Deployed     : ${kpis['total_repair_vault_deployed_m']:.2f}M ALV-BC")
    print(f"External Leakage Prevented      : ${kpis['total_leakage_prevented_m']:.2f}M CAD")
    print(f"Adversarial Attacks Blocked     : {kpis['adversarial_attacks_blocked']}/{kpis['adversarial_attacks_total']}")
    print(f"Active Inference Sidecar Latency: {kpis['sidecar_avg_latency_us']} us avg ({kpis['sidecar_max_latency_us']} us max)")
    print(f"Saved full simulation JSON to   : {out_path}")


if __name__ == "__main__":
    main()
