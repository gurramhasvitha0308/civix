import pytest
from app.models.project import Project
from app.services.anomaly_detection.cost_detector import CostAnomalyDetector

def test_cost_detector_positive_planted_anomaly(db_session):
    """
    Positive Test: Confirm planted cost outlier (PRJ-COST-OUTLIER-001)
    is flagged with high cost anomaly score (> 0.75).
    """
    detector = CostAnomalyDetector()
    outlier_project = db_session.query(Project).filter(Project.id == "PRJ-COST-OUTLIER-001").first()
    assert outlier_project is not None

    score, evidence = detector.evaluate(db_session, outlier_project)

    assert score >= 0.75, f"Expected cost anomaly score >= 0.75, got {score}"
    assert evidence["cost_ratio_vs_peer"] > 3.0
    assert "Sanctioned cost" in evidence["explanation"]

def test_cost_detector_negative_normal_project(db_session):
    """
    Negative Test: Confirm a standard project within standard cost band (e.g. PRJ-0001 or PRJ-0002)
    does NOT trigger false positive (cost anomaly score < 0.2).
    """
    detector = CostAnomalyDetector()
    normal_project = db_session.query(Project).filter(
        Project.id != "PRJ-COST-OUTLIER-001",
        Project.work_type == "Drinking Water Borewell"
    ).first()

    assert normal_project is not None
    score, evidence = detector.evaluate(db_session, normal_project)

    assert score < 0.2, f"Expected normal project cost score < 0.2 (no false positive), got {score}"
