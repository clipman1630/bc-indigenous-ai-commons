"""Automated invariant test suite for the BC First Nations AI & Care Commons (ALV-BC)."""

import unittest

from src.aliveness_stablecoin import AlivenessCommonsLedger, CareCommonsAsset, SACWorkoutState
from src.banking_federation import IndigenousBankingFederation
from src.constitution_sidecar import (
    GovernanceVerdict,
    HomeostaticConstitutionSidecar,
    OCAPArtifact,
    OCAPProvenanceAttestor,
    ProposedCommonsAction,
)
from src.simulation import build_founding_bc_commons, run_ten_year_simulation
from src.telemetry_oracle import ExogenousAlivenessOracle, SensorReading


class TestBCIndigenousAICommons(unittest.TestCase):
    def setUp(self) -> None:
        self.attestor = OCAPProvenanceAttestor()
        self.sidecar = HomeostaticConstitutionSidecar(attestor=self.attestor)
        self.oracle = ExogenousAlivenessOracle(attestor=self.attestor, min_quorum_k=3)
        self.banking = IndigenousBankingFederation()
        self.ledger = AlivenessCommonsLedger(banking=self.banking, sidecar=self.sidecar)

    def _sign(self, nation: str, aid: str, payload: dict) -> OCAPArtifact:
        return self.attestor.sign(OCAPArtifact(artifact_id=aid, nation_id=nation, payload=payload))

    def test_ocap_sacred_knowledge_cannot_be_signed_or_ingested(self) -> None:
        sacred = OCAPArtifact(
            artifact_id="sacred-01",
            nation_id="haida-nation",
            payload={"protocol": "sacred_ceremony"},
            classification="sacred_off_ledger",
        )
        with self.assertRaises(PermissionError):
            self.attestor.sign(sacred)

        ok, reason = self.attestor.verify(sacred)
        self.assertFalse(ok)
        self.assertEqual(reason, "SACRED_KNOWLEDGE_OFF_LEDGER_SHIELD")

    def test_ocap_tamper_detection_and_quarantine(self) -> None:
        art = self._sign("tsilhqotin-nation", "data-01", {"salmon_count": 42000})
        # Tamper with payload after signing
        art.payload["salmon_count"] = 0
        dec = self.sidecar.evaluate(
            ProposedCommonsAction(
                action_id="tamper-test",
                action_type="update_telemetry",
                nation_id="tsilhqotin-nation",
                artifact=art,
            )
        )
        self.assertFalse(dec.allowed)
        self.assertEqual(dec.verdict, GovernanceVerdict.QUARANTINE_BREACH)
        self.assertIn("ARTICLE_IV_SPOOFED_HMAC_SIGNATURE", dec.reason_codes)

    def test_sidecar_dynamic_precision_annealing_and_zhatukua_escalation(self) -> None:
        # 1. Valid sovereign action -> low gamma, approved cleanly (no Dark-Room paralysis)
        good_art = self._sign("haida-nation", "good-01", {"op": "salmon_habitat"})
        dec_good = self.sidecar.evaluate(
            ProposedCommonsAction(
                action_id="good-op",
                action_type="mint_alv_care_asset",
                nation_id="haida-nation",
                artifact=good_art,
                ecological_impact_delta=0.10,
                requires_fpic=True,
                fpic_verified=True,
            )
        )
        self.assertTrue(dec_good.allowed)
        self.assertEqual(dec_good.verdict, GovernanceVerdict.APPROVE_CARE_COMMONS)

        # 2. Missing FPIC -> gamma sharpens dramatically and escalates to Council (Zhátukua)
        fpic_art = self._sign("haida-nation", "fpic-01", {"op": "new_corridor"})
        dec_fpic = self.sidecar.evaluate(
            ProposedCommonsAction(
                action_id="missing-fpic",
                action_type="territorial_land_use_change",
                nation_id="haida-nation",
                artifact=fpic_art,
                requires_fpic=True,
                fpic_verified=False,
            )
        )
        self.assertFalse(dec_fpic.allowed)
        self.assertEqual(dec_fpic.verdict, GovernanceVerdict.HALT_AND_CONSULT_COUNCIL)
        self.assertGreater(dec_fpic.gamma_precision, dec_good.gamma_precision + 3.0)

    def test_sidecar_triggers_bioregional_repair_under_ecological_stress(self) -> None:
        art = self._sign("secwepemc-nation", "stress-01", {"op": "discretionary_spend"})
        dec = self.sidecar.evaluate(
            ProposedCommonsAction(
                action_id="eco-stress-test",
                action_type="discretionary_distribution",
                nation_id="secwepemc-nation",
                artifact=art,
                current_ecological_index=0.52,  # Below 0.65 constitutional floor
            )
        )
        self.assertFalse(dec.allowed)
        self.assertEqual(dec.verdict, GovernanceVerdict.INVOKE_BIOREGIONAL_REPAIR)

    def test_sidecar_blocks_land_alienation_and_compound_usury(self) -> None:
        art_land = self._sign("tsilhqotin-nation", "land-01", {"collateral": "unceded_title"})
        bad_asset = CareCommonsAsset(
            asset_id="BAD-LAND",
            nation_id="tsilhqotin-nation",
            asset_class="old_growth_biodiversity_trust",
            title="Foreclosable Forest Deed",
            stewardship_valuation_cad=10_000_000.0,
            annual_aliveness_yield_rate=0.06,
            encumbers_ancestral_land_title=True,
        )
        ok, dec = self.ledger.tokenize_care_commons_asset(bad_asset, art_land)
        self.assertFalse(ok)
        self.assertEqual(dec.verdict, GovernanceVerdict.QUARANTINE_BREACH)
        self.assertEqual(len(self.ledger.tokenized_assets), 0)

        art_usury = self._sign("secwepemc-nation", "usury-01", {"apr": 1200})
        ok_u, dec_u = self.ledger.issue_care_commons_credit(
            "BAD-CRED",
            "secwepemc-nation",
            "housing-coop",
            "Predatory bridge debt",
            5_000_000.0,
            art_usury,
            apr_bps=1200,
            uses_compound_usury=True,
        )
        self.assertFalse(ok_u)
        self.assertEqual(dec_u.verdict, GovernanceVerdict.QUARANTINE_BREACH)
        self.assertEqual(len(self.ledger.credit_agreements), 0)

    def test_oracle_rejects_spoofed_whale_sensor(self) -> None:
        r1 = SensorReading("s1", "watershed_hydrology", "watershed_salmon_health", 0.88, self._sign("haida-nation", "s1", {"v": 0.88}))
        r2 = SensorReading("s2", "satellite_canopy", "old_growth_biodiversity", 0.90, self._sign("haida-nation", "s2", {"v": 0.90}))
        r3 = SensorReading("s3", "care_coop_index", "community_care_wellbeing", 0.85, self._sign("secwepemc-nation", "s3", {"v": 0.85}))
        r4 = SensorReading("s4", "fnbc_reserve_audit", "reserve_solvency_score", 1.00, self._sign("bc-federation-bus", "s4", {"v": 1.00}))
        r5 = SensorReading("s5", "macro_contagion_feed", "extractive_contagion_shield", 0.95, self._sign("bc-federation-bus", "s5", {"v": 0.95}))
        spoof = SensorReading(
            "whale-attack",
            "macro_contagion_feed",
            "watershed_salmon_health",
            0.01,
            OCAPArtifact("spoof", "haida-nation", {"v": 0.01}, signature_hmac="security.nation_ocap_hmac:fake"),
        )
        vec = self.oracle.aggregate([r1, r2, r3, r4, r5, spoof])
        self.assertTrue(vec.quorum_met)
        self.assertEqual(vec.verified_sensor_count, 5)
        self.assertEqual(vec.rejected_sensor_count, 1)
        self.assertAlmostEqual(vec.watershed_salmon_health, 0.88, places=4)

    def test_sac_quarantine_blocks_bank_run_while_keeping_local_commerce_100pct_live(self) -> None:
        attestor, sidecar, oracle, banking, ledger = build_founding_bc_commons()

        # Simulate extreme 3-sigma global meltdown + ecological shock triggering QUARANTINE (>= 0.88)
        crash_sensors = [
            SensorReading("h1", "watershed_hydrology", "watershed_salmon_health", 0.30, self._sign("haida-nation", "c1", {"v": 0.30})),
            SensorReading("g1", "satellite_canopy", "old_growth_biodiversity", 0.35, self._sign("haida-nation", "c2", {"v": 0.35})),
            SensorReading("c1", "care_coop_index", "community_care_wellbeing", 0.65, self._sign("secwepemc-nation", "c3", {"v": 0.65})),
            SensorReading("r1", "fnbc_reserve_audit", "reserve_solvency_score", 0.05, self._sign("bc-federation-bus", "c4", {"v": 0.05})),
            SensorReading("m1", "macro_contagion_feed", "extractive_contagion_shield", 0.01, self._sign("bc-federation-bus", "c5", {"v": 0.01})),
        ]
        # Register same keys in attestor -> use attestor from build_founding_bc_commons
        for sr in crash_sensors:
            attestor.sign(sr.artifact)
        vec = oracle.aggregate(crash_sensors)
        state = ledger.update_sac_state_from_telemetry(vec)
        self.assertEqual(state, SACWorkoutState.QUARANTINE)

        # Community zero-usury credit repayments must auto-pause
        self.assertTrue(all(c.paused_for_homeostasis for c in ledger.credit_agreements.values()))

        # Speculative outbound run is paused cleanly
        run_res = ledger.redeem_to_extractive_fiat("treasury-haida-nation", 5_000_000.0)
        self.assertEqual(run_res["status"], "PAUSED_BY_SAC_QUARANTINE")
        self.assertEqual(run_res["redeemed_cad_net"], 0.0)

        # Yet local zero-fee intra-Commons trade continues uninterrupted at 1.00 par!
        before = ledger.balances["treasury-secwepemc-nation"]
        ok = ledger.transfer_intra_commons("treasury-haida-nation", "treasury-secwepemc-nation", 1_000_000.0)
        self.assertTrue(ok)
        self.assertAlmostEqual(ledger.balances["treasury-secwepemc-nation"], before + 1_000_000.0, places=2)

    def test_ten_year_simulation_invariants(self) -> None:
        report = run_ten_year_simulation()
        kpis = report["summary_kpis"]
        self.assertEqual(kpis["adversarial_attacks_blocked"], kpis["adversarial_attacks_total"])
        self.assertEqual(kpis["ancestral_land_foreclosures"], 0)
        self.assertEqual(kpis["commons_usury_interest_paid_m"], 0.0)
        self.assertGreaterEqual(kpis["min_liquid_reserve_ratio_across_10yrs"], 1.00)
        self.assertGreater(kpis["year10_aliveness_index"], kpis["year10_extractive_eco_index"])
        self.assertGreater(kpis["year10_commons_net_new_wealth_m"], kpis["year10_extractive_gross_rev_share_m"] * 10)
        self.assertLess(kpis["sidecar_avg_latency_us"], 1500.0)


if __name__ == "__main__":
    unittest.main()
