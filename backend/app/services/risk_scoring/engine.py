import json
import datetime
from pathlib import Path
from typing import Dict, Any, List, Tuple
from sqlalchemy.orm import Session

from app.models.project import Project
from app.models.anomaly_signal import AnomalySignal
from app.models.risk_score import RiskScore
from app.services.anomaly_detection.cost_detector import CostAnomalyDetector
from app.services.anomaly_detection.delay_detector import DelayAnomalyDetector
from app.services.anomaly_detection.duplicate_detector import DuplicateAnomalyDetector
from app.services.anomaly_detection.utilization_detector import UtilizationAnomalyDetector

WEIGHTS_FILE = Path(__file__).parent.parent.parent / "core" / "risk_weights.json"

def load_risk_config() -> Dict[str, Any]:
    if WEIGHTS_FILE.exists():
        with open(WEIGHTS_FILE, "r") as f:
            return json.load(f)
    return {
        "weights": {"cost": 0.35, "delay": 0.30, "duplicate": 0.20, "utilization": 0.15},
        "tiers": {"high_threshold": 0.65, "medium_threshold": 0.35}
    }

class RiskScoringEngine:
    """
    Combines independent detector anomaly signals into an explainable composite risk score per project.
    Uses configurable JSON signal weights for Phase 1 MVP, leaving an extension point for trained XGBoost.
    """

    def __init__(self):
        self.detectors = [
            CostAnomalyDetector(),
            DelayAnomalyDetector(),
            DuplicateAnomalyDetector(),
            UtilizationAnomalyDetector()
        ]
        self.config = load_risk_config()

    def evaluate_and_save_project(self, db: Session, project: Project) -> RiskScore:
        """
        Runs all detector micro-services, saves individual AnomalySignals, and calculates composite RiskScore.
        """
        weights = self.config.get("weights", {})
        high_thresh = self.config.get("tiers", {}).get("high_threshold", 0.65)
        med_thresh = self.config.get("tiers", {}).get("medium_threshold", 0.35)

        total_weight = sum(weights.values()) or 1.0
        weighted_score_sum = 0.0
        contributing_signals = {}

        # Delete existing old signals/scores for clean update
        db.query(AnomalySignal).filter(AnomalySignal.project_id == project.id).delete()
        db.query(RiskScore).filter(RiskScore.project_id == project.id).delete()

        now = datetime.datetime.utcnow()

        for detector in self.detectors:
            sig_type = detector.signal_type
            score, evidence = detector.evaluate(db, project)

            # Persist individual anomaly signal
            sig_model = AnomalySignal(
                project_id=project.id,
                signal_type=sig_type,
                score=score,
                evidence_json=evidence,
                computed_at=now
            )
            db.add(sig_model)

            # Weight contribution calculation
            w = weights.get(sig_type, 0.25)
            weighted_score_sum += (score * w)
            contributing_signals[sig_type] = {
                "score": score,
                "weight": w,
                "contribution": round((score * w) / total_weight, 4),
                "explanation": evidence.get("explanation", "")
            }

        final_risk_score = round(min(1.0, weighted_score_sum / total_weight), 4)

        if final_risk_score >= high_thresh:
            tier = "high"
        elif final_risk_score >= med_thresh:
            tier = "medium"
        else:
            tier = "low"

        risk_score_model = RiskScore(
            project_id=project.id,
            risk_score=final_risk_score,
            risk_tier=tier,
            contributing_signals_json=contributing_signals,
            computed_at=now
        )
        db.add(risk_score_model)
        db.commit()
        db.refresh(risk_score_model)

        return risk_score_model

    def run_pipeline_all_projects(self, db: Session) -> Dict[str, Any]:
        """
        Runs the full risk scoring pipeline across all projects in the database.
        """
        projects = db.query(Project).all()
        processed = 0
        high_risk_count = 0
        medium_risk_count = 0
        low_risk_count = 0

        for p in projects:
            res = self.evaluate_and_save_project(db, p)
            processed += 1
            if res.risk_tier == "high":
                high_risk_count += 1
            elif res.risk_tier == "medium":
                medium_risk_count += 1
            else:
                low_risk_count += 1

        return {
            "status": "success",
            "processed_projects": processed,
            "high_risk_count": high_risk_count,
            "medium_risk_count": medium_risk_count,
            "low_risk_count": low_risk_count
        }
