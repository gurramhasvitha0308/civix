import pytest
from app.models.project import Project
from app.services.risk_scoring.engine import RiskScoringEngine
from app.services.risk_scoring.xgboost_engine import XGBoostRiskEngine

def test_risk_scoring_engine_weighted_sum(db_session):
    """
    Test that RiskScoringEngine correctly evaluates all detector signals,
    applies config weights from risk_weights.json, and assigns appropriate risk tiers.
    """
    engine = RiskScoringEngine()
    outlier = db_session.query(Project).filter(Project.id == "PRJ-COST-OUTLIER-001").first()
    assert outlier is not None

    risk_score = engine.evaluate_and_save_project(db_session, outlier)

    assert risk_score.risk_score > 0.3
    assert risk_score.risk_tier in ["high", "medium"]
    assert "cost" in risk_score.contributing_signals_json
    assert "delay" in risk_score.contributing_signals_json

def test_pipeline_run_all(db_session):
    """
    Test end-to-end execution of risk pipeline across all database projects.
    """
    engine = RiskScoringEngine()
    summary = engine.run_pipeline_all_projects(db_session)

    assert summary["status"] == "success"
    assert summary["processed_projects"] >= 200
    assert (summary["high_risk_count"] + summary["medium_risk_count"]) >= 1
