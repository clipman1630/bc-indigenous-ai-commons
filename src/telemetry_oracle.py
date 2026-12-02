"""
Exogenous k-of-n Bioregional & Social Telemetry Oracle (SAC Architecture).

Computes the 5-Signal Aliveness & Stability Vector deterministically from
cryptographically attested primary sensors (hydrology, satellite canopy,
Indigenous Guardians, community care cooperatives, and FNBC/FNFA reserve audits)
rather than whale-manipulable crypto token votes or corporate self-reports.
"""

from __future__ import annotations

import statistics
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

from .constitution_sidecar import OCAPArtifact, OCAPProvenanceAttestor


@dataclass
class SensorReading:
    sensor_id: str
    sensor_type: str  # "watershed_hydrology" | "satellite_canopy" | "indigenous_guardian" | "care_coop_index" | "fnbc_reserve_audit" | "macro_contagion_feed"
    signal_name: str  # One of the 5 canonical signals
    value: float  # Normalized [0.0, 1.0]
    artifact: OCAPArtifact


@dataclass
class FiveSignalAlivenessVector:
    watershed_salmon_health: float
    old_growth_biodiversity: float
    community_care_wellbeing: float
    reserve_solvency_score: float
    extractive_contagion_shield: float
    bioregional_aliveness_index: float
    sac_stress_score: float
    quorum_met: bool
    verified_sensor_count: int
    rejected_sensor_count: int
    rejected_reasons: List[str]

    def to_dict(self) -> Dict[str, object]:
        return {
            "watershed_salmon_health": round(self.watershed_salmon_health, 4),
            "old_growth_biodiversity": round(self.old_growth_biodiversity, 4),
            "community_care_wellbeing": round(self.community_care_wellbeing, 4),
            "reserve_solvency_score": round(self.reserve_solvency_score, 4),
            "extractive_contagion_shield": round(self.extractive_contagion_shield, 4),
            "bioregional_aliveness_index": round(self.bioregional_aliveness_index, 4),
            "sac_stress_score": round(self.sac_stress_score, 4),
            "quorum_met": self.quorum_met,
            "verified_sensor_count": self.verified_sensor_count,
            "rejected_sensor_count": self.rejected_sensor_count,
            "rejected_reasons": self.rejected_reasons,
        }


class ExogenousAlivenessOracle:
    """
    Deterministic k-of-n multi-sensor oracle immune to whale voting and wash-reporting.
    Uses median aggregation across cryptographically attested sensors per signal.
    """

    CANONICAL_SIGNALS = (
        "watershed_salmon_health",
        "old_growth_biodiversity",
        "community_care_wellbeing",
        "reserve_solvency_score",
        "extractive_contagion_shield",
    )

    def __init__(self, attestor: OCAPProvenanceAttestor, min_quorum_k: int = 3):
        self.attestor = attestor
        self.min_quorum_k = min_quorum_k

    def aggregate(self, readings: List[SensorReading]) -> FiveSignalAlivenessVector:
        verified_by_signal: Dict[str, List[float]] = {sig: [] for sig in self.CANONICAL_SIGNALS}
        verified_count = 0
        rejected_count = 0
        rejected_reasons: List[str] = []

        for r in readings:
            ok, reason = self.attestor.verify(r.artifact)
            if not ok:
                rejected_count += 1
                rejected_reasons.append(f"{r.sensor_id}:{reason}")
                continue
            if r.signal_name not in verified_by_signal:
                rejected_count += 1
                rejected_reasons.append(f"{r.sensor_id}:UNKNOWN_SIGNAL")
                continue
            clamped = max(0.0, min(1.0, float(r.value)))
            verified_by_signal[r.signal_name].append(clamped)
            verified_count += 1

        # Compute robust median per signal; fail-conservative (0.50) if a signal lacks sensors
        values: Dict[str, float] = {}
        signals_present = 0
        for sig in self.CANONICAL_SIGNALS:
            if verified_by_signal[sig]:
                values[sig] = statistics.median(verified_by_signal[sig])
                signals_present += 1
            else:
                values[sig] = 0.50

        quorum_met = verified_count >= self.min_quorum_k and signals_present >= 3

        # Bioregional Aliveness Index (weighted toward living ecology + community care)
        bai = (
            0.30 * values["watershed_salmon_health"]
            + 0.25 * values["old_growth_biodiversity"]
            + 0.30 * values["community_care_wellbeing"]
            + 0.15 * values["reserve_solvency_score"]
        )

        # SAC Stress Score (0.0 = calm, 1.0 = severe shock)
        # Driven by external extractive contagion, reserve strain, or quorum failure
        solvency_stress = max(0.0, 1.0 - values["reserve_solvency_score"])
        contagion_stress = max(0.0, 1.0 - values["extractive_contagion_shield"])
        ecological_stress = max(0.0, 0.70 - min(values["watershed_salmon_health"], values["old_growth_biodiversity"]))
        quorum_penalty = 0.0 if quorum_met else 0.45

        sac_stress = min(
            1.0,
            0.55 * contagion_stress + 0.30 * solvency_stress + 0.25 * ecological_stress + quorum_penalty,
        )

        return FiveSignalAlivenessVector(
            watershed_salmon_health=values["watershed_salmon_health"],
            old_growth_biodiversity=values["old_growth_biodiversity"],
            community_care_wellbeing=values["community_care_wellbeing"],
            reserve_solvency_score=values["reserve_solvency_score"],
            extractive_contagion_shield=values["extractive_contagion_shield"],
            bioregional_aliveness_index=bai,
            sac_stress_score=sac_stress,
            quorum_met=quorum_met,
            verified_sensor_count=verified_count,
            rejected_sensor_count=rejected_count,
            rejected_reasons=rejected_reasons,
        )
