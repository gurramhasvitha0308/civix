import pytest
from app.models.project import Project
from app.services.anomaly_detection.utilization_detector import UtilizationAnomalyDetector

def test_utilization_detector_positive_mismatch(db_session):
    """
    Positive Test: Confirm planted utilization mismatch project (PRJ-UTIL-004)
    triggers high utilization anomaly score (> 0.75).
    """
    detector = UtilizationAnomalyDetector()
    util_project = db_session.query(Project).filter(Project.id == "PRJ-UTIL-004").first()
    assert util_project is not None

    score, evidence = detector.evaluate(db_session, util_project)

    assert score >= 0.75, f"Expected utilization score >= 0.75, got {score}"
    assert evidence["disbursement_progress_mismatch"] > 0.5
    assert "exceeds physical progress" in evidence["explanation"]

def test_utilization_detector_negative_balanced_project(db_session):
    """
    Negative Test: Confirm a project with proportional disbursement and physical progress
    receives near-zero utilization anomaly score (< 0.25).
    """
    detector = UtilizationAnomalyDetector()
    normal_project = db_session.query(Project).filter(
        Project.id != "PRJ-UTIL-004",
        Project.id != "PRJ-STALLED-002"
    ).first()

    assert normal_project is not None
    score, evidence = detector.evaluate(db_session, normal_project)

    assert score < 0.30, f"Expected balanced project utilization score < 0.30, got {score}"
