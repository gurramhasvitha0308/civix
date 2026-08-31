import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from pathlib import Path
import sys

# Add backend and root directory to path
backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))
sys.path.insert(0, str(backend_dir.parent))

from app.db.session import Base
from app.models import Project, Expenditure, ProgressReport
from app.services.ingestion.loader import load_seed_data
from app.services.feature_engineering.peer_grouper import PeerGrouper

TEST_DATABASE_URL = "sqlite:///:memory:"

@pytest.fixture(scope="function")
def db_session():
    engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = TestingSessionLocal()

    # Load seed data into in-memory SQLite
    seed_dir = backend_dir.parent / "data" / "seed"
    from data.seed.generate_seed import save_seed_files
    save_seed_files()
    load_seed_data(db, seed_dir)
    PeerGrouper.recompute_peer_groups(db)

    yield db

    db.close()
    Base.metadata.drop_all(bind=engine)
