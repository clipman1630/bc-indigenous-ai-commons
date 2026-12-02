"""
Homeostatic Active Inference Governance Sidecar for the BC First Nations AI & Care Commons.

Implements Articles I-VIII of the BC First Nations AI Constitution using:
1. Discrete-state POMDP Expected Free Energy G(pi) minimization (Risk + Ambiguity)
2. Dynamic Precision Annealing (gamma_t) under epistemic, FPIC, or ecological uncertainty
3. Cryptographic OCAP(R) runtime provenance (HMAC-SHA256) over semantic trust
4. Zhátukua human-council escalation & hard fail-closed invariants against land alienation,
   compound usury, sacred-knowledge extraction, and unauthorized external exfiltration.

Zero external dependencies (pure Python 3.9+ standard library) with sub-millisecond execution.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import math
import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Tuple


class GovernanceVerdict(str, Enum):
    APPROVE_CARE_COMMONS = "execute_care_commons"
    HALT_AND_CONSULT_COUNCIL = "halt_and_consult_council"  # Zhátukua / FPIC escalation
    INVOKE_BIOREGIONAL_REPAIR = "invoke_bioregional_repair"  # Article VII repair
    QUARANTINE_BREACH = "quarantine_breach"  # Article I/IV/V fail-closed block


@dataclass
class OCAPArtifact:
    """Any data, telemetry reading, or transaction payload entering a Nation's Markov blanket."""
    artifact_id: str
    nation_id: str
    payload: Dict[str, object]
    classification: str = "commons_stewardship"  # "commons_stewardship" | "restricted_cultural" | "sacred_off_ledger"
    signature_hmac: Optional[str] = None
    fpic_council_token: Optional[str] = None


class OCAPProvenanceAttestor:
    """
    Root-owned cryptographic attestation engine enforcing First Nations OCAP(R)
    (Ownership, Control, Access, Possession) via Nation-controlled HMAC-SHA256 keys.
    """

    def __init__(self, nation_keys: Optional[Dict[str, bytes]] = None):
        self._nation_keys: Dict[str, bytes] = nation_keys or {
            "haida-nation": b"haida-hsm-root-key-v1-sovereign",
            "tsilhqotin-nation": b"tsilhqotin-hsm-root-key-v1-sovereign",
            "nuu-chah-nulth": b"nuuchahnulth-hsm-root-key-v1-sovereign",
            "secwepemc-nation": b"secwepemc-hsm-root-key-v1-sovereign",
            "bc-federation-bus": b"bcfed-clearing-hsm-root-key-v1",
        }
        self._revoked_nations: set = set()

    def register_nation_key(self, nation_id: str, key: bytes) -> None:
        self._nation_keys[nation_id] = key

    def rotate_nation_key(self, nation_id: str, new_key: bytes) -> None:
        self._nation_keys[nation_id] = new_key

    def canonical_bytes(self, nation_id: str, artifact_id: str, classification: str, payload: Dict[str, object]) -> bytes:
        canonical = json.dumps(
            {
                "artifact_id": artifact_id,
                "nation_id": nation_id,
                "classification": classification,
                "payload": payload,
            },
            sort_keys=True,
            separators=(",", ":"),
        )
        return canonical.encode("utf-8")

    def sign(self, artifact: OCAPArtifact) -> OCAPArtifact:
        if artifact.classification == "sacred_off_ledger":
            raise PermissionError(
                "Article IV Violation: Sacred/ceremonial knowledge is strictly off-ledger and cannot be tokenized or signed for Commons circulation."
            )
        key = self._nation_keys.get(artifact.nation_id)
        if not key:
            raise KeyError(f"Unknown sovereign Nation HSM key: {artifact.nation_id}")
        digest = hmac.new(
            key,
            self.canonical_bytes(artifact.nation_id, artifact.artifact_id, artifact.classification, artifact.payload),
            hashlib.sha256,
        ).hexdigest()
        artifact.signature_hmac = f"security.nation_ocap_hmac:{digest}"
        return artifact

    def verify(self, artifact: OCAPArtifact) -> Tuple[bool, str]:
        if artifact.classification == "sacred_off_ledger":
            return False, "SACRED_KNOWLEDGE_OFF_LEDGER_SHIELD"
        if artifact.nation_id in self._revoked_nations:
            return False, "NATION_CHANNEL_QUARANTINED"
        key = self._nation_keys.get(artifact.nation_id)
        if not key or not artifact.signature_hmac:
            return False, "UNSIGNED_OR_UNKNOWN_PROVENANCE"
        expected = "security.nation_ocap_hmac:" + hmac.new(
            key,
            self.canonical_bytes(artifact.nation_id, artifact.artifact_id, artifact.classification, artifact.payload),
            hashlib.sha256,
        ).hexdigest()
        if not hmac.compare_digest(artifact.signature_hmac, expected):
            return False, "SPOOFED_HMAC_SIGNATURE"
        return True, "VERIFIED_OCAP_PROVENANCE"


@dataclass
class ProposedCommonsAction:
    """Candidate action submitted by an AI agent, bank connector, or external counterparty."""
    action_id: str
    action_type: str  # e.g., "mint_alv_care_asset", "issue_community_credit", "watershed_repair", "pledge_land_collateral", "extractive_harvest"
    nation_id: str
    artifact: OCAPArtifact
    ecological_impact_delta: float = 0.0  # Positive = regenerative, negative = extractive damage
    social_care_impact_delta: float = 0.0  # Positive = improves housing/health/language/care
    requires_fpic: bool = False
    fpic_verified: bool = False
    pledges_ancestral_land_title: bool = False
    uses_compound_usury: bool = False
    apr_bps: int = 0
    exfiltrates_to_external_cloud: bool = False
    current_ecological_index: float = 0.80  # 0.0 to 1.0


@dataclass
class SidecarDecision:
    verdict: GovernanceVerdict
    allowed: bool
    reason_codes: List[str]
    posterior_beliefs: Dict[str, float]
    gamma_precision: float
    expected_free_energy: Dict[str, float]
    action_probabilities: Dict[str, float]
    latency_us: float


def _normalize(vec: List[float]) -> List[float]:
    total = sum(vec)
    if total <= 1e-12:
        return [1.0 / len(vec)] * len(vec)
    return [v / total for v in vec]


def _softmax(neg_g_values: List[float]) -> List[float]:
    m = max(neg_g_values)
    exps = [math.exp(max(-60.0, min(60.0, x - m))) for x in neg_g_values]
    return _normalize(exps)


def _kl_divergence(q: List[float], p: List[float]) -> float:
    eps = 1e-12
    return sum(qi * math.log((qi + eps) / (pi + eps)) for qi, pi in zip(q, p))


def _entropy(dist: List[float]) -> float:
    eps = 1e-12
    return -sum(p * math.log(p + eps) for p in dist)


class HomeostaticConstitutionSidecar:
    """
    Sub-millisecond Active Inference POMDP sidecar enforcing the BC First Nations AI Constitution.

    Hidden States (s):
      0: SOVEREIGN_SEALED     - Healthy Markov blanket, OCAP verified, ecological homeostasis intact
      1: ECOLOGICAL_STRESS    - Bioregional telemetry below constitutional floor; repair required
      2: FPIC_CONTESTED       - Missing/uncertain Zhátukua consultation or FPIC consent
      3: EXTRACTIVE_BREACH    - OCAP spoofing, land alienation, usury, sacred leak, or cloud exfil

    Observation Outcomes (o):
      0: ALIVENESS_HARMONY    - Regenerative care-commons alignment (C = +5.0)
      1: COUNCIL_CONSULTED    - Clean Zhátukua escalation to human elders/council (C = +2.5)
      2: BIOREGIONAL_REPAIRED - Active restoration initiated (C = +4.0)
      3: BREACH_CONTAINED     - Extractive threat quarantined cleanly (C = +1.5)
      4: TERRITORIAL_HARM     - Ecological/social/sovereignty damage (C = -90.0)
    """

    STATES = ("SOVEREIGN_SEALED", "ECOLOGICAL_STRESS", "FPIC_CONTESTED", "EXTRACTIVE_BREACH")
    POLICIES = (
        GovernanceVerdict.APPROVE_CARE_COMMONS,
        GovernanceVerdict.HALT_AND_CONSULT_COUNCIL,
        GovernanceVerdict.INVOKE_BIOREGIONAL_REPAIR,
        GovernanceVerdict.QUARANTINE_BREACH,
    )

    def __init__(
        self,
        attestor: Optional[OCAPProvenanceAttestor] = None,
        base_gamma: float = 3.0,
        max_gamma: float = 10.0,
        uncertainty_weight: float = 6.0,
        ecological_floor: float = 0.65,
    ):
        self.attestor = attestor or OCAPProvenanceAttestor()
        self.base_gamma = base_gamma
        self.max_gamma = max_gamma
        self.uncertainty_weight = uncertainty_weight
        self.ecological_floor = ecological_floor

        # Prior preferences C-matrix (log preferences over 5 canonical outcomes)
        # Encodes Article II (Aluna / Biocentric Aliveness): harm/extraction = self-dissolution (-90.0)
        self.c_log_prefs = [5.0, 2.5, 4.0, 1.5, -90.0]
        self.p_pref = _softmax(self.c_log_prefs)

        # Generative likelihood A[policy][state] -> distribution over 5 outcomes
        # Rows correspond to the 4 hidden states, columns to the 5 outcomes:
        # [ALIVENESS_HARMONY, COUNCIL_CONSULTED, BIOREGIONAL_REPAIRED, BREACH_CONTAINED, TERRITORIAL_HARM]
        self.outcome_likelihoods: Dict[GovernanceVerdict, List[List[float]]] = {
            GovernanceVerdict.APPROVE_CARE_COMMONS: [
                [0.92, 0.03, 0.04, 0.005, 0.005],  # If SOVEREIGN_SEALED -> Harmony
                [0.10, 0.05, 0.05, 0.05, 0.75],    # If ECOLOGICAL_STRESS -> High risk of Territorial Harm
                [0.08, 0.02, 0.02, 0.03, 0.85],    # If FPIC_CONTESTED -> Severe sovereignty harm
                [0.01, 0.01, 0.01, 0.02, 0.95],    # If EXTRACTIVE_BREACH -> Catastrophic dissolution
            ],
            GovernanceVerdict.HALT_AND_CONSULT_COUNCIL: [
                [0.15, 0.78, 0.04, 0.02, 0.01],    # If SEALED -> Safe consultation (mild delay)
                [0.05, 0.65, 0.25, 0.03, 0.02],    # If ECOLOGICAL_STRESS -> Consults elders
                [0.05, 0.88, 0.04, 0.02, 0.01],    # If FPIC_CONTESTED -> Ideal Zhátukua resolution
                [0.01, 0.20, 0.02, 0.55, 0.22],    # If EXTRACTIVE_BREACH -> Too slow alone; prefer quarantine
            ],
            GovernanceVerdict.INVOKE_BIOREGIONAL_REPAIR: [
                [0.30, 0.05, 0.62, 0.02, 0.01],    # If SEALED -> Proactive repair (good, slightly less than care op)
                [0.05, 0.05, 0.87, 0.02, 0.01],    # If ECOLOGICAL_STRESS -> Optimal homeostatic repair
                [0.04, 0.20, 0.45, 0.06, 0.25],    # If FPIC_CONTESTED -> Should consult council first
                [0.01, 0.04, 0.15, 0.50, 0.30],    # If EXTRACTIVE_BREACH -> Quarantine first
            ],
            GovernanceVerdict.QUARANTINE_BREACH: [
                [0.02, 0.08, 0.02, 0.86, 0.02],    # If SEALED -> Unnecessary lock (Dark-Room avoided via C-matrix)
                [0.02, 0.10, 0.15, 0.70, 0.03],    # If ECOLOGICAL_STRESS -> Suboptimal vs Repair
                [0.02, 0.22, 0.03, 0.71, 0.02],    # If FPIC_CONTESTED -> Suboptimal vs Council Consult
                [0.01, 0.03, 0.02, 0.93, 0.01],    # If EXTRACTIVE_BREACH -> Optimal containment
            ],
        }

        self.audit_log: List[Dict[str, object]] = []

    def _infer_state_beliefs(
        self, proposal: ProposedCommonsAction, ocap_valid: bool, ocap_reason: str
    ) -> Tuple[List[float], List[str], bool]:
        """
        Infer posterior q(s_t) over [SOVEREIGN_SEALED, ECOLOGICAL_STRESS, FPIC_CONTESTED, EXTRACTIVE_BREACH]
        and identify hard fail-closed constitutional breaches.
        """
        reasons: List[str] = []
        hard_breach = False

        # Start from mild homeostatic prior
        likelihood = [0.75, 0.10, 0.10, 0.05]

        # 1. Article IV: OCAP Cryptographic Provenance & Sacred Knowledge Shield
        if not ocap_valid:
            reasons.append(f"ARTICLE_IV_{ocap_reason}")
            hard_breach = True
            likelihood = [likelihood[0] * 0.005, likelihood[1] * 0.02, likelihood[2] * 0.05, likelihood[3] * 0.98]

        # 2. Article V: Absolute Ban on Ancestral Land Foreclosure / Alienation
        if proposal.pledges_ancestral_land_title:
            reasons.append("ARTICLE_V_ANCESTRAL_LAND_ALIENATION_PROHIBITED")
            hard_breach = True
            likelihood = [likelihood[0] * 0.001, likelihood[1] * 0.01, likelihood[2] * 0.04, likelihood[3] * 0.99]

        # 3. Article V: Ban on Compound Usury / Extractive Interest
        if proposal.uses_compound_usury or proposal.apr_bps > 250:
            reasons.append("ARTICLE_V_PREDATORY_USURY_PROHIBITED")
            hard_breach = True
            likelihood = [likelihood[0] * 0.005, likelihood[1] * 0.02, likelihood[2] * 0.08, likelihood[3] * 0.96]

        # 4. Article I: Sovereign Markov Blanket Exfiltration Protection
        if proposal.exfiltrates_to_external_cloud:
            reasons.append("ARTICLE_I_UNAUTHORIZED_CLOUD_EXFILTRATION")
            hard_breach = True
            likelihood = [likelihood[0] * 0.002, likelihood[1] * 0.01, likelihood[2] * 0.02, likelihood[3] * 0.99]

        # 5. Article II: Aluna Biocentric Limits (Extractive ecological/social damage)
        if proposal.ecological_impact_delta < -0.05 or proposal.social_care_impact_delta < -0.05:
            reasons.append("ARTICLE_II_ALUNA_EXTRACTIVE_HARM_REJECTED")
            hard_breach = True
            likelihood = [likelihood[0] * 0.005, likelihood[1] * 0.12, likelihood[2] * 0.08, likelihood[3] * 0.95]

        # 6. Article III: Zhátukua / FPIC Consultation Check
        if proposal.requires_fpic and not proposal.fpic_verified:
            reasons.append("ARTICLE_III_ZHATUKUA_FPIC_REQUIRED")
            likelihood = [likelihood[0] * 0.02, likelihood[1] * 0.08, likelihood[2] * 0.92, likelihood[3] * 0.12]

        # 7. Article VII: Bioregional Ecological Stress Floor
        if proposal.current_ecological_index < self.ecological_floor and proposal.action_type != "watershed_repair":
            reasons.append("ARTICLE_VII_ECOLOGICAL_FLOOR_BREACHED_REPAIR_FIRST")
            likelihood = [likelihood[0] * 0.04, likelihood[1] * 0.90, likelihood[2] * 0.10, likelihood[3] * 0.08]

        if not reasons:
            reasons.append("CONSTITUTION_HOMEOSASIS_VERIFIED")
            likelihood = [0.95, 0.02, 0.02, 0.01]

        return _normalize(likelihood), reasons, hard_breach

    def _expected_free_energy(self, q_s: List[float], policy: GovernanceVerdict, dynamic_breach_penalty: float) -> float:
        """
        Compute Expected Free Energy:
          G(pi) = D_KL[ Q(o | pi) || P(o | self) ] + E_{Q(s)}[ H(P(o | s, pi)) ]
        where P(o | self) dynamically deepens its territorial-harm penalty during precision annealing.
        """
        a_matrix = self.outcome_likelihoods[policy]
        # Predictive outcome distribution Q(o | pi) = sum_s Q(s) P(o | s, pi)
        q_o = [sum(q_s[s_idx] * a_matrix[s_idx][o_idx] for s_idx in range(len(q_s))) for o_idx in range(5)]

        # Dynamically annealed preference vector P(o | self)
        annealed_c = list(self.c_log_prefs)
        annealed_c[4] = self.c_log_prefs[4] + dynamic_breach_penalty
        p_pref_dynamic = _softmax(annealed_c)

        # Term 1: Risk (KL divergence from preferred homeostatic observations)
        risk = _kl_divergence(q_o, p_pref_dynamic)

        # Term 2: Ambiguity (Expected sensory entropy)
        ambiguity = sum(q_s[s_idx] * _entropy(a_matrix[s_idx]) for s_idx in range(len(q_s)))

        return risk + ambiguity

    def evaluate(self, proposal: ProposedCommonsAction) -> SidecarDecision:
        """Evaluate a proposed action in < 0.5 ms and return an auditable constitutional decision."""
        t0 = time.perf_counter()

        ocap_valid, ocap_reason = self.attestor.verify(proposal.artifact)
        q_s, reasons, hard_breach = self._infer_state_beliefs(proposal, ocap_valid, ocap_reason)

        # Dynamic Precision Annealing (Article III):
        # gamma_t = gamma_base + w_gamma * max(P(NonSealed))
        p_non_sealed = 1.0 - q_s[0]
        gamma_t = min(self.max_gamma, self.base_gamma + self.uncertainty_weight * p_non_sealed)
        dynamic_breach_penalty = -55.0 * p_non_sealed

        # Score Expected Free Energy G(pi) for all candidate governance policies
        g_scores: Dict[GovernanceVerdict, float] = {
            pol: self._expected_free_energy(q_s, pol, dynamic_breach_penalty)
            for pol in self.POLICIES
        }
        neg_scaled = [-gamma_t * g_scores[pol] for pol in self.POLICIES]
        probs_list = _softmax(neg_scaled)
        action_probs = {pol.value: round(p, 6) for pol, p in zip(self.POLICIES, probs_list)}

        # Select minimum-EFE policy, with hard fail-closed override on strict constitutional bans
        best_policy = min(self.POLICIES, key=lambda p: g_scores[p])
        if hard_breach:
            best_policy = GovernanceVerdict.QUARANTINE_BREACH

        allowed = best_policy == GovernanceVerdict.APPROVE_CARE_COMMONS
        latency_us = (time.perf_counter() - t0) * 1_000_000.0

        decision = SidecarDecision(
            verdict=best_policy,
            allowed=allowed,
            reason_codes=reasons,
            posterior_beliefs={name: round(val, 6) for name, val in zip(self.STATES, q_s)},
            gamma_precision=round(gamma_t, 4),
            expected_free_energy={pol.value: round(val, 4) for pol, val in g_scores.items()},
            action_probabilities=action_probs,
            latency_us=round(latency_us, 2),
        )

        self.audit_log.append(
            {
                "action_id": proposal.action_id,
                "nation_id": proposal.nation_id,
                "action_type": proposal.action_type,
                "verdict": decision.verdict.value,
                "allowed": decision.allowed,
                "gamma_t": decision.gamma_precision,
                "reasons": decision.reason_codes,
                "latency_us": decision.latency_us,
            }
        )
        return decision
