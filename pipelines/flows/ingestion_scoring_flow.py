from pathlib import Path
import sys

# Ensure backend path is in sys.path
backend_dir = Path(__file__).parent.parent.parent / "backend"
sys.path.insert(0, str(backend_dir))
sys.path.insert(0, str(backend_dir.parent))

from app.db.session import SessionLocal
from app.services.ingestion.loader import load_seed_data
from app.services.feature_engineering.peer_grouper import PeerGrouper
from app.services.risk_scoring.engine import RiskScoringEngine

def run_civix_pipeline():
    """
    Prefect pipeline flow executing end-to-end data ingestion,
    peer group re-computation, and anomaly risk scoring.
    """
    print("Starting CIVIX Automated Data Pipeline...")
    db = SessionLocal()
    try:
        seed_dir = Path(__file__).parent.parent.parent / "data" / "seed"
        if seed_dir.exists():
            load_res = load_seed_data(db, seed_dir)
            print(f"Ingestion result: {load_res}")

        pg_count = PeerGrouper.recompute_peer_groups(db)
        print(f"Recomputed {pg_count} peer groups.")

        engine = RiskScoringEngine()
        score_res = engine.run_pipeline_all_projects(db)
        print(f"Scoring pipeline completed: {score_res}")

    finally:
        db.close()

if __name__ == "__main__":
    run_civix_pipeline()
