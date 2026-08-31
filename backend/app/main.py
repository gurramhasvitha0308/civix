import os
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.db.session import engine, Base, SessionLocal
from app.api.v1.router import api_router
from app.services.ingestion.loader import load_seed_data
from app.services.feature_engineering.peer_grouper import PeerGrouper
from app.services.risk_scoring.engine import RiskScoringEngine

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="CIVIX — AI-powered decision-support platform for MPLAD Scheme monitoring",
    version="1.0.0",
    openapi_url=f"{settings.API_V1_STR}/openapi.json"
)

# Set up CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup_event():
    # Auto-create tables for local execution / MVP
    Base.metadata.create_all(bind=engine)
    
    # Auto seed data if database is empty
    db = SessionLocal()
    try:
        from app.models.project import Project
        project_count = db.query(Project).count()
        if project_count == 0:
            seed_dir = Path(__file__).parent.parent.parent / "data" / "seed"
            if seed_dir.exists():
                print(f"Empty database detected. Loading seed data from {seed_dir}...")
                # Generate seed data if files missing
                from data.seed.generate_seed import save_seed_files
                save_seed_files()
                
                load_seed_data(db, seed_dir)
                PeerGrouper.recompute_peer_groups(db)
                engine_service = RiskScoringEngine()
                engine_service.run_pipeline_all_projects(db)
                print("Seed data successfully loaded and initial risk scores computed!")
    except Exception as e:
        print(f"Startup initialization error: {e}")
    finally:
        db.close()

app.include_router(api_router, prefix=settings.API_V1_STR)

@app.get("/")
def root():
    return {
        "message": "Welcome to CIVIX MPLADS Decision-Support API",
        "docs_url": "/docs",
        "api_v1": settings.API_V1_STR
    }
