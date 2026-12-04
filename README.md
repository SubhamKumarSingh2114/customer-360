# Customer 360 – Customer Data Integration & Master Data Management (MDM) Platform

## 1. Project Introduction
Customer 360 is a full-stack banking Customer Data Integration and Master Data Management (MDM) platform. It ingests customer and transaction data from multiple banking source systems, validates and standardizes records, resolves duplicate identities using exact matching, RapidFuzz fuzzy matching, and Union-Find clustering, applies survivorship rules to generate unified **Golden Records**, and exposes a FastAPI backend with a React + TypeScript dashboard.

## 2. Business Problem
Banks often store customer records across separate systems (Core Banking, Credit Card, Loan Management). The same customer can have different IDs, inconsistent name spellings, varied phone formats, and outdated addresses across systems—leading to fragmented customer views and poor service.

## 3. Project Objectives
- Ingest CSV and JSONL files from multiple banking systems.
- Validate schemas, detect missing/invalid fields, and preserve raw source values.
- Standardize names, emails, phone numbers, and address abbreviations.
- Resolve duplicate identities using exact matching + RapidFuzz (85% configurable threshold) + Union-Find.
- Never auto-merge uncertain matches; route them to a manual review queue.
- Generate Golden Records (`GR000001`, ...) with source ID mappings and survivorship metadata.
- Provide RBAC-secured FastAPI endpoints, audit history for manual corrections, and a React dashboard.

## 4. Technology Stack
- **Backend**: Python 3.11+, FastAPI, SQLAlchemy, Pydantic, Pandas, RapidFuzz, Alembic, Pytest
- **Frontend**: React, TypeScript, Vite, Tailwind CSS, Recharts, Lucide React, React Router, Axios, TanStack Query
- **Database**: PostgreSQL (with SQLite fallback for local development)
- **DevOps**: Docker, Docker Compose, Git

## 5. System Architecture
```mermaid
flowchart LR
    CB[Core Banking CSV] --> ING[Ingestion & Validation]
    CC[Credit Card CSV] --> ING
    LN[Loan System JSONL] --> ING
    TX[Transactions CSV] --> ING
    ING --> CLN[Data Cleaning & Standardization]
    CLN --> MAT[Exact + RapidFuzz Matching]
    MAT --> UF[Union-Find Clustering]
    UF --> SUR[Survivorship & Golden Records]
    SUR --> DB[(PostgreSQL / SQLite)]
    DB --> API[FastAPI REST APIs]
    API --> UI[React + TypeScript Dashboard]
```

## 6. Database Schema
Core tables: `customers`, `source_records`, `source_id_mappings`, `banking_products`, `transactions`, `ingestion_jobs`, `data_quality_issues`, `match_candidates`, `customer_audit_history`, `users`, `review_decisions`.

## 7. Matching Algorithm & Union-Find
- **Exact Matching**: Compares normalized email and normalized 10-digit phone numbers.
- **Fuzzy Matching**: Uses RapidFuzz `token_sort_ratio` on standardized names and addresses with an 85% configurable threshold (a text-similarity threshold, not a probability).
- **Conservative Rules**: Phone number alone never auto-merges two records; uncertain pairs are queued as `Possible` in `match_candidates` for human review.
- **Union-Find**: Disjoint-set data structure with path compression and union by rank groups connected `Confirmed` pairs into unified identity clusters.

## 8. Running Locally

### Backend
```bash
cd customer-360/backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m app.services.seed_data
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```
API docs: `http://localhost:8000/docs`

### Frontend
```bash
cd customer-360/frontend
npm install
npm run dev
```
Dashboard: `http://localhost:5173`

### Docker Compose
```bash
docker compose up --build
```

### Tests
```bash
cd customer-360/backend
.\.venv\Scripts\python.exe -m pytest -v
```

## 9. Demo Accounts
- **Admin**: `admin@customer360.bank` / `Admin@123`
- **Data Analyst**: `analyst@customer360.bank` / `Analyst@123`
- **Reviewer**: `reviewer@customer360.bank` / `Reviewer@123`
- **Read-only User**: `viewer@customer360.bank` / `Viewer@123`
