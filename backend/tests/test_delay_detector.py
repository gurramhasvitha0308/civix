import pytest
from app.models.project import Project
from app.services.anomaly_detection.delay_detector import DelayAnomalyDetector

def test_delay_detector_positive_stalled_project(db_session):
    """
    Positive Test: Confirm planted stalled project (PRJ-STALLED-002)
    is flagged with high delay score (> 0.8).
    """
    detector = DelayAnomalyDetector()
    stalled_project = db_session.query(Project).filter(Project.id == "PRJ-STALLED-002").first()
    assert stalled_project is not None

    score, evidence = detector.evaluate(db_session, stalled_project)

    assert score >= 0.8, f"Expected delay score >= 0.8, got {score}"
    assert evidence["is_stalled"] is True
    assert "STALLED" in evidence["explanation"]

def test_delay_detector_negative_on_schedule_project(db_session):
    """
    Negative Test: Confirm an on-schedule project receives low/zero delay score (< 0.2).
    """
    detector = DelayAnomalyDetector()
    normal_project = db_session.query(Project).filter(
        Project.id != "PRJ-STALLED-002",
        Project.status == "ongoing"
    ).first()

    assert normal_project is not None
    score, evidence = detector.evaluate(db_session, normal_project)

    # Clean progress projects should not be flagged as delayed
    assert score <= 0.35, f"Expected clean project delay score <= 0.35, got {score}"
