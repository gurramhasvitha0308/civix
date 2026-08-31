# CIVIX — MPLADS Decision Support & Anomaly Detection Platform

CIVIX is an AI-powered analytical decision-support platform that monitors projects under the Member of Parliament Local Area Development Scheme (MPLADS). By synthesizing financial expenditure, physical progress, geographical proximity, and peer-group baselines, CIVIX flags high-risk projects for human review while providing full, explainable signal evidence.

---

## Key Features
- **Synthetic Seed Generator**: Generates ~200 projects across 4 work types and 3 states with planted anomalies (cost outlier, stalled project, duplicate pair, utilization mismatch).
- **Ingestion & Validation**: Schema validation, Pydantic bounds checking, and rejected row logging.
- **Small-Sample Peer Resilience**: Peer grouping with sample-size thresholding ($N_{min} = 5$) and fallback hierarchy (`work_type + state + cost_band` → `work_type + state` → `national`).
- **Explainable Anomaly Detectors**:
  - Cost Z-Score (MAD robust Z-score)
  - Delay & Stalled Progress Detector
  - Semantic & Spatial Duplicate Detector
  - Fund Utilization vs Physical Progress Mismatch Detector
- **Decision Support Risk Queue**: Sortable, filterable React dashboard table with plain-language evidence panels and official review workflow (`verify`, `escalate`, `dismiss`).

---

## Local Development Setup

### 1. Backend Setup (FastAPI & Python 3.11+)
```bash
cd backend
pip install -r requirements.txt

# Run Unit Tests
pytest tests/ -v

# Start FastAPI Development Server
uvicorn app.main:app --reload --port 8000
```
API Documentation will be available at [http://localhost:8000/docs](http://localhost:8000/docs).

---

### 2. Frontend Setup (React + TypeScript + Vite + Tailwind)
```bash
cd frontend
npm install
npm run dev
```
Dashboard will be available at [http://localhost:3000](http://localhost:3000).

---

## Project Structure
```
civix/
├── backend/
│   ├── app/
│   │   ├── api/                # FastAPI Routers (projects, risk_scores, review_actions)
│   │   ├── core/               # Configuration & risk weights JSON
│   │   ├── db/                 # SQLAlchemy 2.0 Engine & Session
│   │   ├── models/             # SQLAlchemy Data Models
│   │   ├── schemas/            # Pydantic Schemas
│   │   ├── services/
│   │   │   ├── ingestion/      # Data validator & seed loader
│   │   │   ├── feature_engineering/  # Peer grouper & metrics calculator
│   │   │   ├── anomaly_detection/    # Cost, Delay, Duplicate, Utilization detectors
│   │   │   └── risk_scoring/   # Weighted sum Risk Scoring Engine
│   │   └── main.py             # FastAPI App Entrypoint
│   ├── tests/                  # Pytest test suite (positive + negative test cases)
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── api/                # API client
│   │   ├── components/         # Navbar, RiskQueueTable, AlertDetailModal, EvidencePanel
│   │   ├── pages/              # Dashboard
│   │   └── types/              # TypeScript interfaces
│   └── package.json
├── data/
│   └── seed/                   # Synthetic seed generator (generate_seed.py)
└── docs/
    └── architecture.md         # Architecture & formulation guide
```
