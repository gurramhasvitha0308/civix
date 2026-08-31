import pytest
from app.models.project import Project
from app.services.anomaly_detection.duplicate_detector import DuplicateAnomalyDetector

def test_duplicate_detector_positive_planted_pair(db_session):
    """
    Positive Test: Confirm planted duplicate pair (PRJ-DUP-003A and PRJ-DUP-003B)
    triggers high duplicate anomaly score (> 0.75).
    """
    detector = DuplicateAnomalyDetector()
    project_a = db_session.query(Project).filter(Project.id == "PRJ-DUP-003A").first()
    assert project_a is not None

    score, evidence = detector.evaluate(db_session, project_a)

    assert score >= 0.75, f"Expected duplicate score >= 0.75, got {score}"
    assert evidence["best_match"] is not None
    assert evidence["best_match"]["matched_project_id"] == "PRJ-DUP-003B"
    assert "High duplicate match" in evidence["explanation"]

def test_duplicate_detector_negative_distinct_project(db_session):
    """
    Negative Test: Confirm a project with distinct description and unique location
    receives low duplicate score (< 0.35).
    """
    detector = DuplicateAnomalyDetector()
    unique_project = db_session.query(Project).filter(Project.id == "PRJ-COST-OUTLIER-001").first()
    assert unique_project is not None

    score, evidence = detector.evaluate(db_session, unique_project)

    assert score < 0.35, f"Expected unique project duplicate score < 0.35, got {score}"
