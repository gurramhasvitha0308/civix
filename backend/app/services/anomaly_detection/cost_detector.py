import numpy as np
from typing import Dict, Any, Tuple
from sqlalchemy.orm import Session
from app.models.project import Project
from app.services.anomaly_detection.base import BaseAnomalyDetector
from app.services.feature_engineering.peer_grouper import PeerGrouper

class CostAnomalyDetector(BaseAnomalyDetector):
    """
    Detects cost anomalies by evaluating the project's sanctioned cost against its peer group.
    Uses robust Median Absolute Deviation (MAD) Z-Score to prevent outlier distortion.
    Applies small sample fallbacks and flags low confidence when N < 5.
    """

    @property
    def signal_type(self) -> str:
        return "cost"

    def evaluate(self, db: Session, project: Project) -> Tuple[float, Dict[str, Any]]:
        peer_projects, fallback_level, is_low_confidence = PeerGrouper.get_peer_projects_with_fallback(db, project)

        peer_costs = [p.sanctioned_cost for p in peer_projects]
        n_peers = len(peer_costs)

        if n_peers <= 1:
            return 0.0, {
                "signal": "cost",
                "score": 0.0,
                "reason": "Insufficient peer data for cost comparison",
                "peer_group_level": fallback_level,
                "low_confidence": True
            }

        costs_arr = np.array(peer_costs)
        median_cost = float(np.median(costs_arr))
        mean_cost = float(np.mean(costs_arr))
        std_cost = float(np.std(costs_arr)) if len(costs_arr) > 1 else 1.0

        mad = float(np.median(np.abs(costs_arr - median_cost)))
        
        # Robust Z-Score calculation (scaled MAD)
        if mad > 1e-4:
            robust_z = 0.6745 * (project.sanctioned_cost - median_cost) / mad
        elif std_cost > 1e-4:
            robust_z = (project.sanctioned_cost - mean_cost) / std_cost
        else:
            robust_z = 0.0

        # Map Z-Score to normalized score [0, 1]
        # Z <= 1.5 -> ~0.0; Z = 3.0 -> ~0.75; Z >= 4.0 -> 1.0
        if robust_z <= 1.5:
            normalized_score = 0.0
        else:
            normalized_score = min(1.0, float((robust_z - 1.5) / 2.5))

        # If low confidence due to tiny sample size, suppress raw score inflation
        if is_low_confidence:
            normalized_score = min(normalized_score, 0.3)

        cost_ratio = round(project.sanctioned_cost / max(0.1, median_cost), 2)

        evidence = {
            "signal": "cost",
            "score": round(normalized_score, 4),
            "sanctioned_cost": project.sanctioned_cost,
            "peer_median_cost": round(median_cost, 2),
            "peer_mean_cost": round(mean_cost, 2),
            "cost_ratio_vs_peer": cost_ratio,
            "robust_z_score": round(float(robust_z), 2),
            "peer_sample_size": n_peers,
            "peer_group_level": fallback_level,
            "low_confidence": is_low_confidence,
            "explanation": f"Sanctioned cost of ₹{project.sanctioned_cost}L is {cost_ratio}x the peer group median of ₹{round(median_cost, 2)}L ({fallback_level}, n={n_peers})."
        }

        return round(normalized_score, 4), evidence
