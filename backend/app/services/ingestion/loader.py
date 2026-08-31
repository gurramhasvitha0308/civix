import json
import datetime
from pathlib import Path
from typing import Dict, Any, List
from sqlalchemy.orm import Session

from app.models.project import Project
from app.models.expenditure import Expenditure
from app.models.progress_report import ProgressReport
from app.services.ingestion.validator import validate_project_record

def load_seed_data(db: Session, seed_dir: Path) -> Dict[str, Any]:
    """
    Ingests projects, expenditures, and progress reports into the database.
    If seed JSON files are missing on disk, automatically generates in-memory synthetic dataset.
    """
    projects_file = seed_dir / "seed_projects.json"
    expenditures_file = seed_dir / "seed_expenditures.json"
    progress_file = seed_dir / "seed_progress_reports.json"

    raw_projects, raw_expenditures, raw_progress = None, None, None

    # Check multiple candidate directories
    candidate_dirs = [
        seed_dir,
        Path(__file__).parent.parent.parent.parent.parent / "data" / "seed",
        Path(__file__).parent.parent.parent.parent / "data" / "seed",
        Path("/tmp/seed")
    ]

    for c_dir in candidate_dirs:
        p_f = c_dir / "seed_projects.json"
        if p_f.exists():
            with open(p_f, "r") as f:
                raw_projects = json.load(f)
            with open(c_dir / "seed_expenditures.json", "r") as f:
                raw_expenditures = json.load(f)
            with open(c_dir / "seed_progress_reports.json", "r") as f:
                raw_progress = json.load(f)
            break

    # If missing, dynamically generate in-memory synthetic data
    if raw_projects is None:
        try:
            from data.seed.generate_seed import generate_synthetic_dataset
            raw_projects, raw_expenditures, raw_progress = generate_synthetic_dataset(200)
        except Exception:
            from data.seed.generate_seed import generate_synthetic_dataset
            raw_projects, raw_expenditures, raw_progress = generate_synthetic_dataset(200)

    inserted_projects = 0
    rejected_projects = []

    for raw_p in raw_projects:
        is_valid, validated_p, error_reason = validate_project_record(raw_p)
        if not is_valid:
            rejected_projects.append({"record": raw_p, "reason": error_reason})
            continue

        existing = db.query(Project).filter(Project.id == validated_p.id).first()
        if existing:
            continue

        p_data = validated_p.model_dump()
        if isinstance(p_data["sanction_date"], str):
            p_data["sanction_date"] = datetime.date.fromisoformat(p_data["sanction_date"])

        db_project = Project(**p_data)
        db.add(db_project)
        inserted_projects += 1

    db.commit()

    # Load Expenditures
    inserted_exp = 0
    for raw_exp in raw_expenditures:
        exp_date = datetime.date.fromisoformat(raw_exp["date"]) if isinstance(raw_exp["date"], str) else raw_exp["date"]
        db_exp = Expenditure(
            project_id=raw_exp["project_id"],
            date=exp_date,
            amount=raw_exp["amount"],
            payment_mode=raw_exp["payment_mode"],
            vendor_name=raw_exp["vendor_name"]
        )
        db.add(db_exp)
        inserted_exp += 1

    # Load Progress Reports
    inserted_prog = 0
    for raw_prog in raw_progress:
        prog_date = datetime.date.fromisoformat(raw_prog["report_date"]) if isinstance(raw_prog["report_date"], str) else raw_prog["report_date"]
        db_prog = ProgressReport(
            project_id=raw_prog["project_id"],
            report_date=prog_date,
            percent_complete=raw_prog["percent_complete"],
            remarks=raw_prog.get("remarks"),
            photo_url=raw_prog.get("photo_url")
        )
        db.add(db_prog)
        inserted_prog += 1

    db.commit()

    return {
        "status": "success",
        "inserted_projects": inserted_projects,
        "rejected_projects_count": len(rejected_projects),
        "rejected_projects": rejected_projects,
        "inserted_expenditures": inserted_exp,
        "inserted_progress_reports": inserted_prog
    }
