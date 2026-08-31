from typing import Dict, Any, Tuple
from sqlalchemy.orm import Session
from app.models.project import Project
from app.services.anomaly_detection.base import BaseAnomalyDetector
from app.services.feature_engineering.metrics_calculator import compute_project_metrics

class DelayAnomalyDetector(BaseAnomalyDetector):
    """
    Detects project implementation delays and stalled progress.
    Flags projects that exceed expected durations without corresponding physical completion.
    """

    @property
    def signal_type(self) -> str:
        return "delay"

    def evaluate(self, db: Session, project: Project) -> Tuple[float, Dict[str, Any]]:
        metrics = compute_project_metrics(db, project)

        days_elapsed = metrics["days_elapsed"]
        expected_days = metrics["expected_duration_days"]
        pct_complete = metrics["latest_percent_complete"]
        overdue_days = metrics["overdue_days"]
        is_stalled = metrics["is_stalled"]

        # Expected completion ratio based on time elapsed
        time_ratio = days_elapsed / max(1, expected_days)
        expected_progress = min(100.0, time_ratio * 100.0)

        # Progress deficit
        progress_deficit = max(0.0, expected_progress - pct_complete)

        # Calculate anomaly score
        if is_stalled or (pct_complete == 0.0 and overdue_days > 30):
            score = 0.95
            reason = f"Project is STALLED. 0% progress reported despite {overdue_days} days overdue."
        elif overdue_days > 0 and pct_complete < 50.0:
            delay_severity = min(1.0, (overdue_days / expected_days) * (1.0 - (pct_complete / 100.0)))
            score = min(0.9, 0.4 + delay_severity * 0.5)
            reason = f"Overdue by {overdue_days} days with only {pct_complete}% physical completion."
        elif progress_deficit > 40.0:
            score = min(0.7, (progress_deficit / 100.0))
            reason = f"Significant progress deficit: Expected ~{round(expected_progress)}% but only {pct_complete}% complete."
        else:
            score = 0.0
            reason = f"Progress on schedule ({pct_complete}% complete vs {expected_days} days expected)."

        evidence = {
            "signal": "delay",
            "score": round(score, 4),
            "days_elapsed": days_elapsed,
            "expected_duration_days": expected_days,
            "overdue_days": overdue_days,
            "percent_complete": pct_complete,
            "expected_progress_pct": round(expected_progress, 1),
            "is_stalled": is_stalled,
            "explanation": reason
        }

        return round(score, 4), evidence
