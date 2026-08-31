# CIVIX — Architecture & Data Pipeline Guide

CIVIX is an analytical decision-support platform designed for government officials monitoring Member of Parliament Local Area Development Scheme (MPLADS) infrastructure projects.

---

## High-Level System Architecture

```
[ Seed/Live MPLADS Data ] 
           │
           ▼
┌─────────────────────────┐
│ Ingestion & Validation  │  --> Rejects invalid rows with logged reasons
└──────────┬──────────────┘
           │
           ▼
┌─────────────────────────┐
│   Database Storage      │  (PostgreSQL + PostGIS / SQLite)
└──────────┬──────────────┘
           │
           ▼
┌─────────────────────────┐
│ Peer Grouping & Feature │  --> Dynamic bucketing with sample size fallback (< 5 items)
│    Engineering Engine   │
└──────────┬──────────────┘
           │
           ▼
┌────────────────────────────────────────────────────────┐
│               Detector Micro-Services                  │
├──────────────────┬─────────────────┬───────────────────┤
│ Cost Z-Score     │ Delay & Stall   │ Text & GIS        │ Utilization Ratio │
│ Detector         │ Detector        │ Duplicate Detector│ Detector          │
└──────────────────┴─────────────────┴───────────────────┘
           │
           ▼
┌─────────────────────────┐
│  Configurable Weighted  │  --> Configured in app/core/risk_weights.json
│   Risk Scoring Engine   │
└──────────┬──────────────┘
           │
           ▼
┌─────────────────────────┐
│  Explainability & API   │  --> REST Endpoints for projects, signals & review actions
└──────────┬──────────────┘
           │
           ▼
┌─────────────────────────┐
│  React Dashboard & Map  │  --> Prioritized Risk Queue & Evidence Inspection
└─────────────────────────┘
```

---

## Core Anomaly Detectors & Mathematical Formulations

### 1. Cost Anomaly Detector
- **Feature**: Sanctioned cost per project compared against peer group median cost.
- **Robust Z-Score**:
  $$Z_{cost} = 0.6745 \cdot \frac{x - \text{median}}{\text{MAD}}$$
- **Normalized Anomaly Score**:
  $$S_{cost} = \min\left(1.0, \max\left(0.0, \frac{Z_{cost} - 1.5}{2.5}\right)\right)$$
- **Small-Sample Resilience**: If peer group count $< 5$, fallback to broader `(work_type, state)` or `(work_type, national)`. If count remains $< 5$, `low_confidence: true` is attached and score amplification is suppressed.

### 2. Delay & Stall Detector
- **Features**: Days elapsed since sanction, expected duration, physical completion percentage (`percent_complete`).
- **Stalled Flag**: 0% physical progress past expected milestone date ($S_{delay} = 0.95$).

### 3. Duplicate Work Detector
- **Features**: Jaccard & Transformer text similarity of work descriptions combined with spatial proximity ($\le 100\text{ meters}$) and date window overlap.

### 4. Fund Utilization Detector
- **Features**: Disbursed expenditure ratio vs physical completion ratio.
- **Mismatch**: $\text{Disbursed Ratio} - \text{Progress Ratio} > 0.5 \implies S_{utilization} > 0.5$.

---

## Decision-Support Principles
1. **Human-in-the-Loop**: CIVIX flags projects for official review; it never marks a project as "fraudulent".
2. **Traceability**: Every score links directly to plain-language evidence breakdowns.
3. **Audit Trail**: Every verification, escalation, or dismissal is permanently logged in `review_actions`.
