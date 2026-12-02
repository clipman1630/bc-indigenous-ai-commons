"""
Aliveness Stablecoin (ALV-BC), Tokenized Care Commons Assets, and
SAC Five-State Graduated Workout Clearing Engine.

Protects BC First Nations from exploitation and extractive debt traps by:
  1. Maintaining a >=100% hard liquid par floor (1 ALV-BC = 1.00 CAD) inside
     federally regulated Indigenous banks/trusts (FNBC, FNFA, ANTCO, Peace Hills).
  2. Backing bioregional dividends with non-alienating Tokenized Natural & Social
     Care Assets (watersheds, old-growth forests, clean energy, co-op housing,
     language & elder care) — NEVER foreclosable ancestral land title.
  3. Routing every operation through the Homeostatic Active Inference Constitution Sidecar.
  4. Replacing forced margin liquidations & bank-run collapses with the SAC Five-State
     Graduated Workout (anti-lock brakes) and a 1.5% external leakage shield fee that
     funds the Intergenerational Restoration & Care Treasury.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Tuple

from .banking_federation import IndigenousBankingFederation
from .constitution_sidecar import (
    GovernanceVerdict,
    HomeostaticConstitutionSidecar,
    OCAPArtifact,
    ProposedCommonsAction,
    SidecarDecision,
)
from .telemetry_oracle import FiveSignalAlivenessVector


class SACWorkoutState(str, Enum):
    NORMAL = "NORMAL"          # Stress < 0.20 | 50 ms pacing | 100% normal external redemption cap
    ELEVATED = "ELEVATED"      # Stress < 0.45 | 250 ms pacing | 50% cap | sniper filter engaged
    STRESSED = "STRESSED"      # Stress < 0.70 | 1000 ms pacing | 20% cap | community credit auto-paused
    CRISIS = "CRISIS"          # Stress < 0.88 | 2500 ms pacing | 5% cap | 75% yield -> repair/shield
    QUARANTINE = "QUARANTINE"  # Stress >= 0.88 | External exits halted | 100% intra-Commons trade live


WORKOUT_PARAMS = {
    SACWorkoutState.NORMAL: {"pacing_ms": 50, "external_exit_cap_ratio": 1.00, "pause_credit_repayments": False},
    SACWorkoutState.ELEVATED: {"pacing_ms": 250, "external_exit_cap_ratio": 0.50, "pause_credit_repayments": False},
    SACWorkoutState.STRESSED: {"pacing_ms": 1000, "external_exit_cap_ratio": 0.20, "pause_credit_repayments": True},
    SACWorkoutState.CRISIS: {"pacing_ms": 2500, "external_exit_cap_ratio": 0.05, "pause_credit_repayments": True},
    SACWorkoutState.QUARANTINE: {"pacing_ms": 0, "external_exit_cap_ratio": 0.00, "pause_credit_repayments": True},
}


NATURAL_ASSET_CLASSES = {
    "salmon_watershed_stewardship_unit",
    "old_growth_biodiversity_trust",
    "community_clean_energy_microgrid",
}

SOCIAL_CARE_ASSET_CLASSES = {
    "cooperative_indigenous_housing_trust",
    "elder_youth_care_commons_credit",
    "ancestral_language_revitalization_fund",
}


@dataclass
class CareCommonsAsset:
    """
    Tokenized Natural or Social Care Asset custodied in ANTCO / Peace Hills Trust.
    Represents verified stewardship yields and conservation/care commitments — NEVER
    seizable or alienable title to ancestral land.
    """
    asset_id: str
    nation_id: str
    asset_class: str
    title: str
    stewardship_valuation_cad: float
    annual_aliveness_yield_rate: float  # e.g., 0.055 (5.5% from clean energy, conservation bonds, ecosystem services)
    custodian_code: str = "ANTCO"
    encumbers_ancestral_land_title: bool = False
    fpic_verified: bool = True
    ecological_health_score: float = 0.85

    @property
    def category(self) -> str:
        return "natural" if self.asset_class in NATURAL_ASSET_CLASSES else "social_care"

    def to_dict(self) -> Dict[str, object]:
        return {
            "asset_id": self.asset_id,
            "nation_id": self.nation_id,
            "asset_class": self.asset_class,
            "category": self.category,
            "title": self.title,
            "stewardship_valuation_cad": round(self.stewardship_valuation_cad, 2),
            "annual_aliveness_yield_rate": self.annual_aliveness_yield_rate,
            "custodian_code": self.custodian_code,
            "encumbers_ancestral_land_title": self.encumbers_ancestral_land_title,
            "fpic_verified": self.fpic_verified,
            "ecological_health_score": round(self.ecological_health_score, 4),
        }


@dataclass
class CareCommonsCreditAgreement:
    """Non-extractive, zero-usury community solidarity financing (replaces debt-trap loans)."""
    credit_id: str
    nation_id: str
    borrower_coop: str
    purpose: str
    principal_alv: float
    remaining_principal_alv: float
    apr_bps: int = 0  # Constitutionally 0% base community credit (no compound usury)
    revenue_share_cap_bps: int = 200  # Capped non-compounding solidarity stewardship fee
    paused_for_homeostasis: bool = False
    encumbers_ancestral_land: bool = False


class AlivenessCommonsLedger:
    """
    Core ledger & clearing engine for the BC First Nations Aliveness Stablecoin (ALV-BC).
    """

    def __init__(
        self,
        banking: IndigenousBankingFederation,
        sidecar: HomeostaticConstitutionSidecar,
        external_exit_fee_bps: int = 150,  # 1.5% anti-leakage shield fee -> Care Treasury
    ):
        self.banking = banking
        self.sidecar = sidecar
        self.external_exit_fee_bps = external_exit_fee_bps

        self.sac_state: SACWorkoutState = SACWorkoutState.NORMAL
        self.latest_telemetry: Optional[FiveSignalAlivenessVector] = None

        self.total_alv_supply: float = 0.0
        self.balances: Dict[str, float] = {
            "intergenerational-restoration-treasury": 0.0,
            "homeostatic-repair-vault": 0.0,
        }
        self.tokenized_assets: Dict[str, CareCommonsAsset] = {}
        self.credit_agreements: Dict[str, CareCommonsCreditAgreement] = {}
        self.blocked_extractive_attempts: List[Dict[str, object]] = []
        self.council_escalation_queue: List[Dict[str, object]] = []
        self.total_leakage_prevented_cad: float = 0.0
        self.total_repair_deployed_alv: float = 0.0
        self.intra_commons_volume_alv: float = 0.0

    @property
    def liquid_reserve_ratio(self) -> float:
        if self.total_alv_supply <= 1e-9:
            return 1.0 if self.banking.total_liquid_par_reserves_cad == 0 else float("inf")
        return self.banking.total_liquid_par_reserves_cad / self.total_alv_supply

    @property
    def total_backing_ratio(self) -> float:
        """Combined liquid CAD/FNFA reserves + ANTCO/PHT stewardship trust backing per ALV-BC."""
        if self.total_alv_supply <= 1e-9:
            return 1.0
        total_backing = self.banking.total_liquid_par_reserves_cad + self.banking.total_stewardship_trust_aum_cad
        return total_backing / self.total_alv_supply

    def update_sac_state_from_telemetry(self, telemetry: FiveSignalAlivenessVector) -> SACWorkoutState:
        """
        Deterministically update the SAC Five-State Graduated Workout from the k-of-n oracle.
        Pauses community credit repayments automatically during STRESSED/CRISIS/QUARANTINE.
        """
        self.latest_telemetry = telemetry
        s = telemetry.sac_stress_score
        if s < 0.20:
            self.sac_state = SACWorkoutState.NORMAL
        elif s < 0.45:
            self.sac_state = SACWorkoutState.ELEVATED
        elif s < 0.70:
            self.sac_state = SACWorkoutState.STRESSED
        elif s < 0.88:
            self.sac_state = SACWorkoutState.CRISIS
        else:
            self.sac_state = SACWorkoutState.QUARANTINE

        pause = WORKOUT_PARAMS[self.sac_state]["pause_credit_repayments"]
        for agreement in self.credit_agreements.values():
            agreement.paused_for_homeostasis = bool(pause)

        return self.sac_state

    def _current_eco_index(self) -> float:
        if self.latest_telemetry is None:
            return 0.80
        return min(
            self.latest_telemetry.watershed_salmon_health,
            self.latest_telemetry.old_growth_biodiversity,
        )

    def _record_non_approval(self, proposal: ProposedCommonsAction, decision: SidecarDecision) -> None:
        record = {
            "action_id": proposal.action_id,
            "action_type": proposal.action_type,
            "nation_id": proposal.nation_id,
            "verdict": decision.verdict.value,
            "reasons": decision.reason_codes,
            "gamma_t": decision.gamma_precision,
            "latency_us": decision.latency_us,
        }
        if decision.verdict == GovernanceVerdict.HALT_AND_CONSULT_COUNCIL:
            self.council_escalation_queue.append(record)
        else:
            self.blocked_extractive_attempts.append(record)

    def tokenize_care_commons_asset(
        self,
        asset: CareCommonsAsset,
        artifact: OCAPArtifact,
        liquidity_buffer_fnfa_cad: float = 0.0,
    ) -> Tuple[bool, SidecarDecision]:
        """
        Register a Natural or Social Care Asset in ANTCO / Peace Hills Trust after passing
        the Homeostatic Constitution Sidecar (OCAP provenance, FPIC, zero land alienation).
        """
        if asset.asset_class not in NATURAL_ASSET_CLASSES and asset.asset_class not in SOCIAL_CARE_ASSET_CLASSES:
            raise ValueError(f"Unsupported Care Commons asset class: {asset.asset_class}")

        proposal = ProposedCommonsAction(
            action_id=f"tokenize-{asset.asset_id}",
            action_type="tokenize_care_commons_asset",
            nation_id=asset.nation_id,
            artifact=artifact,
            ecological_impact_delta=0.12 if asset.category == "natural" else 0.04,
            social_care_impact_delta=0.12 if asset.category == "social_care" else 0.06,
            requires_fpic=True,
            fpic_verified=asset.fpic_verified,
            pledges_ancestral_land_title=asset.encumbers_ancestral_land_title,
            current_ecological_index=self._current_eco_index(),
        )
        decision = self.sidecar.evaluate(proposal)
        if not decision.allowed:
            self._record_non_approval(proposal, decision)
            return False, decision

        self.tokenized_assets[asset.asset_id] = asset
        self.banking.register_stewardship_trust_asset(asset.stewardship_valuation_cad, custodian_code=asset.custodian_code)
        if liquidity_buffer_fnfa_cad > 0:
            self.banking.issue_fnfa_resilience_bond(liquidity_buffer_fnfa_cad)
        return True, decision

    def mint_aliveness_stablecoin(
        self,
        nation_id: str,
        recipient_account: str,
        amount_cad: float,
        artifact: OCAPArtifact,
        reserve_source: str = "FNBC",
        fpic_verified: bool = True,
    ) -> Tuple[bool, SidecarDecision]:
        """
        Mint ALV-BC 1:1 backed by segregated CAD reserves (FNBC / PHT) or FNFA pooled
        sovereign resilience bonds, keeping liquid par coverage >= 100%.
        """
        if amount_cad <= 0:
            raise ValueError("Mint amount must be positive.")

        proposal = ProposedCommonsAction(
            action_id=f"mint-{nation_id}-{recipient_account}",
            action_type="mint_alv_bc",
            nation_id=nation_id,
            artifact=artifact,
            ecological_impact_delta=0.05,
            social_care_impact_delta=0.08,
            requires_fpic=False,
            fpic_verified=fpic_verified,
            pledges_ancestral_land_title=False,
            current_ecological_index=self._current_eco_index(),
        )
        decision = self.sidecar.evaluate(proposal)
        if not decision.allowed:
            self._record_non_approval(proposal, decision)
            return False, decision

        if reserve_source in ("FNBC", "PHT"):
            self.banking.deposit_tier1_cad_reserve(amount_cad, institution_code=reserve_source)
        elif reserve_source == "FNFA":
            self.banking.issue_fnfa_resilience_bond(amount_cad)
        else:
            raise ValueError("Reserve source must be FNBC, PHT, or FNFA.")

        self.total_alv_supply += amount_cad
        self.balances[recipient_account] = self.balances.get(recipient_account, 0.0) + amount_cad
        return True, decision

    def transfer_intra_commons(self, sender: str, recipient: str, amount_alv: float) -> bool:
        """
        Zero-fee local transfer inside the BC Indigenous Care Commons.
        Remains 100% operational even when external extractive bridges are in QUARANTINE!
        """
        if amount_alv <= 0:
            raise ValueError("Transfer amount must be positive.")
        if self.balances.get(sender, 0.0) < amount_alv:
            raise ValueError(f"Insufficient ALV-BC balance for {sender}.")
        self.balances[sender] -= amount_alv
        self.balances[recipient] = self.balances.get(recipient, 0.0) + amount_alv
        self.intra_commons_volume_alv += amount_alv
        return True

    def redeem_to_extractive_fiat(
        self,
        account: str,
        requested_alv: float,
    ) -> Dict[str, object]:
        """
        Redeem ALV-BC outward to legacy fiat CAD via FNBC subject to:
          1. SAC Five-State Graduated Workout pacing & anti-run caps (no fire sales)
          2. 1.5% External Leakage Shield Fee -> Intergenerational Care & Restoration Treasury
        """
        if requested_alv <= 0:
            raise ValueError("Redemption amount must be positive.")
        if self.balances.get(account, 0.0) < requested_alv:
            raise ValueError("Insufficient balance for redemption.")

        params = WORKOUT_PARAMS[self.sac_state]
        cap_ratio = float(params["external_exit_cap_ratio"])
        allowed_alv = min(requested_alv, requested_alv * cap_ratio)

        # Ensure FNBC cash reserve cannot be drained below 100% backing of remaining supply
        available_cash = self.banking.institutions["FNBC"].segregated_cad_reserves
        allowed_alv = min(allowed_alv, available_cash)

        if allowed_alv <= 0.0:
            self.total_leakage_prevented_cad += requested_alv
            return {
                "status": "PAUSED_BY_SAC_QUARANTINE",
                "sac_state": self.sac_state.value,
                "pacing_ms": params["pacing_ms"],
                "requested_alv": round(requested_alv, 2),
                "redeemed_cad_net": 0.0,
                "care_treasury_shield_fee": 0.0,
                "throttled_alv": round(requested_alv, 2),
            }

        shield_fee = allowed_alv * (self.external_exit_fee_bps / 10_000.0)
        net_cad_out = allowed_alv - shield_fee

        # Burn net ALV leaving the Commons; route shield fee to Intergenerational Care Treasury
        self.balances[account] -= allowed_alv
        self.total_alv_supply -= net_cad_out
        self.balances["intergenerational-restoration-treasury"] += shield_fee
        self.banking.withdraw_tier1_cad_reserve(net_cad_out, institution_code="FNBC")
        self.total_leakage_prevented_cad += (requested_alv - allowed_alv) + shield_fee

        return {
            "status": "SETTLED_WITH_SAC_PACING" if allowed_alv == requested_alv else "PARTIALLY_PACED_BY_SAC",
            "sac_state": self.sac_state.value,
            "pacing_ms": params["pacing_ms"],
            "requested_alv": round(requested_alv, 2),
            "redeemed_cad_net": round(net_cad_out, 2),
            "care_treasury_shield_fee": round(shield_fee, 2),
            "throttled_alv": round(requested_alv - allowed_alv, 2),
        }

    def issue_care_commons_credit(
        self,
        credit_id: str,
        nation_id: str,
        borrower_coop: str,
        purpose: str,
        principal_alv: float,
        artifact: OCAPArtifact,
        apr_bps: int = 0,
        uses_compound_usury: bool = False,
        pledges_ancestral_land_title: bool = False,
    ) -> Tuple[bool, SidecarDecision]:
        """
        Issue grassroots non-extractive Care Commons credit via NACCA/IFI rails.
        Constitutionally rejects compound usury or ancestral land foreclosure clauses.
        """
        proposal = ProposedCommonsAction(
            action_id=f"credit-{credit_id}",
            action_type="issue_care_commons_credit",
            nation_id=nation_id,
            artifact=artifact,
            ecological_impact_delta=0.05,
            social_care_impact_delta=0.15,
            requires_fpic=False,
            fpic_verified=True,
            pledges_ancestral_land_title=pledges_ancestral_land_title,
            uses_compound_usury=uses_compound_usury,
            apr_bps=apr_bps,
            current_ecological_index=self._current_eco_index(),
        )
        decision = self.sidecar.evaluate(proposal)
        if not decision.allowed:
            self._record_non_approval(proposal, decision)
            return False, decision

        # Fund from FNFA pooled liquidity + NACCA grassroots channel (1:1 par backed)
        self.banking.issue_fnfa_resilience_bond(principal_alv)
        self.banking.deploy_grassroots_care_credit(principal_alv)
        self.total_alv_supply += principal_alv
        self.balances[borrower_coop] = self.balances.get(borrower_coop, 0.0) + principal_alv

        agreement = CareCommonsCreditAgreement(
            credit_id=credit_id,
            nation_id=nation_id,
            borrower_coop=borrower_coop,
            purpose=purpose,
            principal_alv=principal_alv,
            remaining_principal_alv=principal_alv,
            apr_bps=apr_bps,
            paused_for_homeostasis=bool(WORKOUT_PARAMS[self.sac_state]["pause_credit_repayments"]),
            encumbers_ancestral_land=False,
        )
        self.credit_agreements[credit_id] = agreement
        return True, decision

    def distribute_annual_aliveness_dividends(self, nation_treasury_accounts: Dict[str, str]) -> Dict[str, float]:
        """
        Collect verified stewardship yields from Natural & Social Care Assets plus
        FNFA bond coupons (backed by real CAD inflow into FNBC) and distribute them.
        Article VII: If ecological telemetry < 0.70 or SAC is STRESSED/CRISIS, auto-divert
        75% of dividends into the Homeostatic Bioregional Repair Vault first!
        """
        total_yield_cad = 0.0
        per_nation_yield: Dict[str, float] = {}
        for asset in self.tokenized_assets.values():
            # Yield scales with actual verified ecological health (Aliveness alignment)
            realized_yield = asset.stewardship_valuation_cad * asset.annual_aliveness_yield_rate * asset.ecological_health_score
            total_yield_cad += realized_yield
            per_nation_yield[asset.nation_id] = per_nation_yield.get(asset.nation_id, 0.0) + realized_yield

        if total_yield_cad <= 0:
            return {"total_yield_alv": 0.0, "repair_diverted_alv": 0.0, "distributed_to_nations_alv": 0.0}

        # Real cash yield arrives into FNBC reserve, backing newly minted ALV-BC 1:1
        self.banking.deposit_tier1_cad_reserve(total_yield_cad, institution_code="FNBC")
        self.total_alv_supply += total_yield_cad

        ecological_stress = self._current_eco_index() < 0.70 or self.sac_state in (
            SACWorkoutState.STRESSED,
            SACWorkoutState.CRISIS,
            SACWorkoutState.QUARANTINE,
        )
        repair_ratio = 0.75 if ecological_stress else 0.25
        repair_amount = total_yield_cad * repair_ratio
        self.balances["homeostatic-repair-vault"] += repair_amount
        self.total_repair_deployed_alv += repair_amount

        distributable_ratio = 1.0 - repair_ratio
        distributed_total = 0.0
        for nation_id, raw_share in per_nation_yield.items():
            net_share = raw_share * distributable_ratio
            acct = nation_treasury_accounts.get(nation_id, f"treasury-{nation_id}")
            self.balances[acct] = self.balances.get(acct, 0.0) + net_share
            distributed_total += net_share

        return {
            "total_yield_alv": round(total_yield_cad, 2),
            "repair_diverted_alv": round(repair_amount, 2),
            "distributed_to_nations_alv": round(distributed_total, 2),
            "ecological_stress_repair_mode": ecological_stress,
        }

    def snapshot(self) -> Dict[str, object]:
        return {
            "currency": "ALV-BC",
            "par_peg_cad": 1.00,
            "sac_workout_state": self.sac_state.value,
            "total_alv_supply": round(self.total_alv_supply, 2),
            "liquid_reserve_ratio": round(self.liquid_reserve_ratio, 4),
            "total_backing_ratio": round(self.total_backing_ratio, 4),
            "tokenized_care_assets_count": len(self.tokenized_assets),
            "active_zero_usury_credits": len(self.credit_agreements),
            "intergenerational_treasury_alv": round(self.balances["intergenerational-restoration-treasury"], 2),
            "homeostatic_repair_vault_alv": round(self.balances["homeostatic-repair-vault"], 2),
            "intra_commons_volume_alv": round(self.intra_commons_volume_alv, 2),
            "total_leakage_prevented_cad": round(self.total_leakage_prevented_cad, 2),
            "blocked_extractive_attempts_count": len(self.blocked_extractive_attempts),
            "council_escalations_count": len(self.council_escalation_queue),
        }
