import datetime
import pytest
from app.models.project import Project
from app.services.feature_engineering.peer_grouper import PeerGrouper

def test_peer_group_fallback_small_sample(db_session):
    """
    Test that a rare project type with < 5 items in state/cost_band falls back gracefully
    without raising errors and attaches appropriate confidence metadata.
    """
    rare_project = Project(
        id="PRJ-RARE-999",
        mp_name="Test MP",
        constituency="Test Const",
        state="Goa", # State with only 1 project
        district="North Goa",
        work_type="Rare Infrastructure Work",
        description="Rare unique infrastructure project",
        sanctioned_cost=150.0, # >50L cost band
        sanction_date=datetime.date(2025, 1, 1),
        expected_duration_days=100,
        implementing_agency="Goa PWD",
        latitude=15.49,
        longitude=73.82,
        status="ongoing"
    )
    db_session.add(rare_project)
    db_session.commit()

    peer_projects, level_desc, is_low_conf = PeerGrouper.get_peer_projects_with_fallback(db_session, rare_project)

    assert len(peer_projects) >= 1
    assert is_low_conf is True
    assert "Small Sample Group" in level_desc or "National-Level" in level_desc
