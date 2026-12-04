# Customer 360 – Customer Data Integration and Master Data Management Platform

![Python](https://img.shields.io/badge/Python-3.11-blue?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black)
![TypeScript](https://img.shields.io/badge/TypeScript-5.6-3178C6?logo=typescript&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Neon-4169E1?logo=postgresql&logoColor=white)
![Vercel](https://img.shields.io/badge/Frontend-Vercel-000000?logo=vercel&logoColor=white)
![Render](https://img.shields.io/badge/Backend-Render-46E3B7?logo=render&logoColor=black)

---

## Live Application Links

- 🚀 **LIVE DEMO**: [https://frontend-4fxj.vercel.app/](https://frontend-4fxj.vercel.app/)
- ⚙️ **BACKEND API**: [https://customer-360-backend.onrender.com](https://customer-360-backend.onrender.com)
- 📘 **API DOCUMENTATION (Swagger UI)**: [https://customer-360-backend.onrender.com/docs](https://customer-360-backend.onrender.com/docs)
- ❤️ **HEALTH CHECK**: [https://customer-360-backend.onrender.com/health](https://customer-360-backend.onrender.com/health)

---

## 1. Project Overview

In banking organizations, customer data is often fragmented across independent operational systems such as **Core Banking**, **Credit Card**, and **Loan Management**. The same customer may appear with different IDs, inconsistent name spellings, varied phone formats, and outdated addresses.

**Customer 360** solves this by ingesting multi-source customer and transaction data, validating and standardizing attributes, resolving duplicate identities with exact + fuzzy matching and Union-Find clustering, and applying survivorship rules to produce unified **Golden Records**.

---

## 2. Key Features

- **Multi-Source Customer Data Integration**: Ingests records from Core Banking, Credit Card, Loan System, and Transactions.
- **CSV & JSONL Ingestion**: Validates file extensions, required columns, mandatory fields, and duplicate source IDs while preserving raw source values.
- **Data Cleaning & Standardization**: Normalizes names, lowercases/validates emails, standardizes 10-digit phone numbers, and expands address abbreviations.
- **Exact & Fuzzy Matching**: Combines exact email/phone matching with RapidFuzz (`token_sort_ratio`, 85% configurable threshold) on names and addresses.
- **Union-Find Duplicate Grouping**: Groups connected `Confirmed` matches into identity clusters using path compression and union by rank.
- **Manual Review Queue**: Routes uncertain (`Possible`) matches for human approval/rejection rather than auto-merging.
- **Golden Record Generation**: Applies survivorship rules to create unified `GR000001` profiles with full source-ID traceability.
- **Customer 360 Profiles**: Tabbed view of personal details, source mappings, banking products, transactions, and audit history.
- **Transaction Management**: Links transactions to Golden Records with search, filtering, sorting, and pagination.
- **Data Quality Monitoring**: Tracks missing emails, missing phones, duplicate IDs, and overall data quality score.
- **Interactive Dashboard & REST API**: Live KPIs, Recharts visualizations, and JWT + RBAC-secured FastAPI endpoints.

---

## 3. Technology Stack

- **Frontend**: React 18, TypeScript, Vite, Tailwind CSS, Recharts, Lucide React, React Router, Axios, TanStack Query
- **Backend**: Python 3.11, FastAPI, SQLAlchemy, Pydantic, Uvicorn, Alembic
- **Data Processing**: Pandas, RapidFuzz, Union-Find
- **Database**: Neon PostgreSQL (SQLite fallback for local development)
- **Deployment**: Vercel (Frontend), Render (Backend), GitHub (Source Control), Docker & Docker Compose

---

## 4. System Architecture

```mermaid
flowchart TD
    A["Frontend (Vercel)"] -->|HTTPS REST APIs| B["FastAPI Backend (Render)"]
    B -->|SQLAlchemy + SSL| C["Neon PostgreSQL Database"]
```

---

## 5. Identity Resolution Methodology

1. **Exact Matching**: Compares standardized emails and normalized 10-digit phone numbers.
2. **Fuzzy Matching (RapidFuzz)**: Computes `token_sort_ratio` similarity on standardized names and addresses against a configurable `85%` threshold *(note: 85% string similarity is a text-comparison threshold, not an 85% identity probability)*.
3. **Conservative Rules**: Shared phone numbers alone are never auto-merged; uncertain pairs are queued as `Possible` in `match_candidates` for manual review.
4. **Union-Find Clustering**: Groups `Confirmed` matching pairs into connected components.
5. **Survivorship & Golden Records**: Selects trusted values (Core Banking > Loan System > Credit Card, non-empty, most recent) and generates `GR000001` Golden Records.

---

## 6. Database Architecture

Normalized relational schema in PostgreSQL:
- `customers` (Golden Records)
- `source_records` (raw + standardized ingested records)
- `source_id_mappings` (source IDs → Golden Record IDs)
- `banking_products` (accounts, credit cards, loans)
- `transactions` (linked to Golden Records)
- `ingestion_jobs` & `data_quality_issues`
- `match_candidates` & `review_decisions`
- `customer_audit_history` & `users`

---

## 7. Project Results (Verified)

- **3,115** customer source records ingested (1,560 Core Banking, 975 Credit Card, 580 Loan System)
- **6,841** transaction records linked (9,956 total landed rows)
- **1,762** Golden Records generated from the synthetic dataset (`seed=42`)
- **13** automated backend tests passing (`pytest -v`)

---

## 8. Installation Instructions (Windows)

### Backend
```powershell
cd customer-360\backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m app.services.seed_data
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

### Frontend
```powershell
cd customer-360\frontend
npm install
npm run dev
```

---

## 9. Environment Variables

Configure via `.env` (never commit `.env` files):

**Backend (`backend/.env.example`)**
- `DATABASE_URL=postgresql+psycopg2://<user>:<password>@<host>/<db>?sslmode=require`
- `SECRET_KEY=<secure-random-secret>`
- `ALGORITHM=HS256`
- `ACCESS_TOKEN_EXPIRE_MINUTES=60`
- `FUZZY_MATCH_THRESHOLD=85.0`
- `CORS_ORIGINS=["https://frontend-4fxj.vercel.app","http://localhost:5173"]`

**Frontend (`frontend/.env.example`)**
- `VITE_API_URL=https://customer-360-backend.onrender.com/api`

---

## 10. Deployment Architecture

- **Vercel**: Hosts the React + Vite SPA (`frontend/`), with `VITE_API_URL` injected at build time and SPA routing via `frontend/vercel.json`.
- **Render**: Hosts the FastAPI backend (`backend/`), configured via `render.yaml` with `PYTHON_VERSION=3.11.9` and `/health` health checks.
- **Neon PostgreSQL**: Cloud-hosted serverless PostgreSQL database connected over SSL.

---

## 11. Screenshots

- *Executive Overview Dashboard* — *(screenshot placeholder)*
- *Identity Matching* — *(screenshot placeholder)*
- *Golden Records* — *(screenshot placeholder)*
- *Customer Profile* — *(screenshot placeholder)*
- *Transaction Management* — *(screenshot placeholder)*

---

## 12. Future Enhancements

- Incremental / streaming data ingestion
- Multi-attribute probabilistic identity resolution
- Enhanced audit monitoring and alerting
- Automated scheduled data-quality pipelines

---

## 13. Author

**Subham Kumar Singh**
