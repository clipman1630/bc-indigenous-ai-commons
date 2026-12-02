"""
Coordinated Indigenous Banking & Sovereign Reserve Federation (Canada / BC).

Models the federated institutional reserve, fiduciary trust, capital pooling,
and grassroots credit rails across real Canadian Indigenous financial institutions:
  - First Nations Bank of Canada (FNBC): Tier-1 federally regulated reserve custody & CAD rails
  - All Nations Trust Company (ANTCO, Kamloops BC): BC fiduciary stewardship trusts
  - Peace Hills Trust (Samson Cree Nation): National Indigenous trust & intergenerational vaults
  - First Nations Finance Authority (FNFA, BC): Collective municipal-grade capital markets & resilience bonds
  - NACCA / Member IFIs & Credit Unions: Grassroots Care Commons credit & enterprise support
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List


@dataclass
class IndigenousFinancialInstitution:
    code: str
    name: str
    institution_type: str
    headquarters: str
    indigenous_ownership_desc: str
    role_in_commons: str
    segregated_cad_reserves: float = 0.0
    resilience_bond_holdings_cad: float = 0.0
    stewardship_trust_aum_cad: float = 0.0
    care_credit_deployed_cad: float = 0.0

    def to_dict(self) -> Dict[str, object]:
        return {
            "code": self.code,
            "name": self.name,
            "institution_type": self.institution_type,
            "headquarters": self.headquarters,
            "indigenous_ownership": self.indigenous_ownership_desc,
            "role_in_commons": self.role_in_commons,
            "segregated_cad_reserves": round(self.segregated_cad_reserves, 2),
            "resilience_bond_holdings_cad": round(self.resilience_bond_holdings_cad, 2),
            "stewardship_trust_aum_cad": round(self.stewardship_trust_aum_cad, 2),
            "care_credit_deployed_cad": round(self.care_credit_deployed_cad, 2),
        }


@dataclass
class HistoricalExtractionLedgerEntry:
    """Article VII transparent accounting of resource wealth extracted vs. returned."""
    period_label: str
    sector: str
    gross_extracted_value_cad: float
    provincial_revenue_shared_cad: float
    ecological_liability_estimate_cad: float
    notes: str


class IndigenousBankingFederation:
    """
    Coordinates federally regulated Indigenous banks, trusts, pooled finance authorities,
    and grassroots IFIs to back ALV-BC without surrendering sovereignty to extractive banks.
    """

    def __init__(self) -> None:
        self.institutions: Dict[str, IndigenousFinancialInstitution] = {
            "FNBC": IndigenousFinancialInstitution(
                code="FNBC",
                name="First Nations Bank of Canada",
                institution_type="Federally Regulated Chartered Bank (CDIC Member)",
                headquarters="Saskatoon, SK (National Operations)",
                indigenous_ownership_desc=">80% Indigenous-owned",
                role_in_commons="Tier-1 CAD par reserve custodian, segregated liquidity accounts, and fiat clearing bridge",
            ),
            "ANTCO": IndigenousFinancialInstitution(
                code="ANTCO",
                name="All Nations Trust Company",
                institution_type="BC Indigenous Trust & Economic Development Institution",
                headquarters="Kamloops, BC",
                indigenous_ownership_desc="Indigenous-led BC trust company (est. 1984)",
                role_in_commons="BC fiduciary custodian for non-alienable Natural & Social Care Asset Stewardship Trusts",
            ),
            "PHT": IndigenousFinancialInstitution(
                code="PHT",
                name="Peace Hills Trust",
                institution_type="Federally Regulated Trust Company",
                headquarters="Maskwacis, AB (8 Regional Offices incl. BC)",
                indigenous_ownership_desc="100% Samson Cree Nation owned (est. 1980)",
                role_in_commons="Intergenerational wealth & treaty/restitution trust administration",
            ),
            "FNFA": IndigenousFinancialInstitution(
                code="FNFA",
                name="First Nations Finance Authority",
                institution_type="First Nations Sovereign Government Financing Authority",
                headquarters="Westbank / Kelowna, BC",
                indigenous_ownership_desc="First Nations government-owned (185+ members, >$3.3B portfolio)",
                role_in_commons="Collective municipal-grade capital pooling & Parametric Bioregional Resilience Bonds",
            ),
            "NACCA": IndigenousFinancialInstitution(
                code="NACCA",
                name="National Aboriginal Capital Corporations Association & Member IFIs",
                institution_type="National Network of 50+ Indigenous Financial Institutions",
                headquarters="Ottawa, ON & BC Regional IFIs",
                indigenous_ownership_desc="Indigenous-governed IFI network",
                role_in_commons="Grassroots Care Commons 0% solidarity credit, co-op housing, and regenerative enterprises",
            ),
        }

        # Baseline historical BC extraction accounting entries (from BC Crossroads report)
        self.extraction_ledger: List[HistoricalExtractionLedgerEntry] = [
            HistoricalExtractionLedgerEntry(
                period_label="1850-2024 (Cumulative Estimate)",
                sector="All Ancestral Territory Resources (Forestry, Mining, Energy, Fisheries, Hydro)",
                gross_extracted_value_cad=2_500_000_000_000.0,
                provincial_revenue_shared_cad=28_250_000_000.0,  # ~1.13% illustrative historical ratio
                ecological_liability_estimate_cad=185_000_000_000.0,
                notes="Preliminary reconstruction in contemporary CAD purchasing power (~$2T-$3T range across ~95% unceded BC).",
            ),
            HistoricalExtractionLedgerEntry(
                period_label="2023-2025 Annual Baseline",
                sector="Forestry, Mining & Energy Annual Exports vs. BC Revenue Sharing",
                gross_extracted_value_cad=34_000_000_000.0,
                provincial_revenue_shared_cad=385_600_000.0,  # 1.13% ratio
                ecological_liability_estimate_cad=2_400_000_000.0,
                notes=">$93M/day resource exports compared with $385.6M projected 2024-25 provincial resource revenue sharing (~1.13%).",
            ),
        ]

    def deposit_tier1_cad_reserve(self, amount_cad: float, institution_code: str = "FNBC") -> None:
        if amount_cad <= 0:
            raise ValueError("Reserve deposit must be positive.")
        if institution_code not in ("FNBC", "PHT"):
            raise ValueError("Tier-1 liquid CAD reserves must be held at FNBC or Peace Hills Trust.")
        self.institutions[institution_code].segregated_cad_reserves += amount_cad

    def withdraw_tier1_cad_reserve(self, amount_cad: float, institution_code: str = "FNBC") -> None:
        if amount_cad <= 0:
            raise ValueError("Withdrawal must be positive.")
        inst = self.institutions[institution_code]
        if inst.segregated_cad_reserves < amount_cad:
            raise ValueError("Insufficient Tier-1 liquid CAD reserve.")
        inst.segregated_cad_reserves -= amount_cad

    def issue_fnfa_resilience_bond(self, principal_cad: float) -> None:
        if principal_cad <= 0:
            raise ValueError("Bond principal must be positive.")
        self.institutions["FNFA"].resilience_bond_holdings_cad += principal_cad

    def register_stewardship_trust_asset(self, value_cad: float, custodian_code: str = "ANTCO") -> None:
        if custodian_code not in ("ANTCO", "PHT"):
            raise ValueError("Stewardship trust assets must be custodied by ANTCO or Peace Hills Trust.")
        self.institutions[custodian_code].stewardship_trust_aum_cad += value_cad

    def deploy_grassroots_care_credit(self, amount_cad: float) -> None:
        self.institutions["NACCA"].care_credit_deployed_cad += amount_cad

    @property
    def total_liquid_par_reserves_cad(self) -> float:
        """Liquid CAD + investment-grade FNFA resilience liquidity backing the 1:1 ALV-BC floor."""
        cash = sum(i.segregated_cad_reserves for i in self.institutions.values())
        bonds = sum(i.resilience_bond_holdings_cad for i in self.institutions.values())
        return cash + bonds

    @property
    def total_stewardship_trust_aum_cad(self) -> float:
        return sum(i.stewardship_trust_aum_cad for i in self.institutions.values())

    def snapshot(self) -> Dict[str, object]:
        return {
            "total_liquid_par_reserves_cad": round(self.total_liquid_par_reserves_cad, 2),
            "total_stewardship_trust_aum_cad": round(self.total_stewardship_trust_aum_cad, 2),
            "total_grassroots_care_credit_cad": round(self.institutions["NACCA"].care_credit_deployed_cad, 2),
            "institutions": {k: v.to_dict() for k, v in self.institutions.items()},
        }
