from typing import Dict, Any, Tuple
from sqlalchemy.orm import Session
from app.models.project import Project
from app.services.anomaly_detection.base import BaseAnomalyDetector
from app.services.feature_engineering.metrics_calculator import compute_project_metrics

class UtilizationAnomalyDetector(BaseAnomalyDetector):
    """
    Detects abnormal fund utilization by comparing financial disbursement ratio against physical completion percentage.
    Flags projects with high fund release but lagging physical progress.
    """

    @property
    def signal_type(self) -> str:
        return "utilization"

    def evaluate(self, db: Session, project: Project) -> Tuple[float, Dict[str, Any]]:
        metrics = compute_project_metrics(db, project)

        disbursed_ratio = metrics["disbursement_ratio"] # e.g. 0.95 (95%)
        pct_complete = metrics["latest_percent_complete"] # e.g. 12.0 (12%)
        progress_ratio = pct_complete / 100.0 # e.g. 0.12

        mismatch = disbursed_ratio - progress_ratio

        if mismatch > 0.5: # Disbursed 50%+ more than physical progress
            score = min(1.0, 0.5 + mismatch * 0.8)
            reason = f"Fund disbursement ({round(disbursed_ratio*100)}%) significantly exceeds physical progress ({pct_complete}%)."
        elif mismatch > 0.25:
            score = round(mismatch * 0.8, 4)
            reason = f"Fund disbursement ({round(disbursed_ratio*100)}%) leads physical completion ({pct_complete}%) by {round(mismatch*100)}%."
        else:
            score = 0.0
            reason = f"Fund utilization matches physical progress ({round(disbursed_ratio*100)}% disbursed vs {pct_complete}% complete)."

        evidence = {
            "signal": "utilization",
            "score": round(score, 4),
            "total_disbursed": metrics["total_disbursed"],
            "disbursement_ratio": round(disbursed_ratio, 4),
            "percent_complete": pct_complete,
            "disbursement_progress_mismatch": round(mismatch, 4),
            "explanation": reason
        }

        return round(score, 4), evidence
