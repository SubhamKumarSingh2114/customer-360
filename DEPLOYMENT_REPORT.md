# Customer 360 – Deployment Report

**Project Name:** Customer 360 – Customer Data Integration & Master Data Management (MDM) Platform  
**Date:** 2026-12-05  

## 1. Repository & Cloud Resources
- **GitHub Repository:** https://github.com/SubhamKumarSingh2114/customer-360 (branch: `main`)
- **Database Provider:** Neon PostgreSQL (`customer-360`, database `neondb`, AWS US East 2)
- **Backend Host:** Render (`customer-360-backend`, configured via `render.yaml` & `backend/runtime.txt`)
- **Frontend Host:** Vercel (`frontend/vercel.json`, Vite + React + TypeScript)

## 2. Verification & Test Results
- **Backend Automated Tests (`pytest -v`):** 13 passed in 5.65s (`test_union_find.py`, `test_ingestion_cleaning.py`, `test_matching_golden.py`, `test_api.py`).
- **Frontend TypeScript Check (`tsc -b`):** Passed with 0 errors.
- **Synthetic Dataset Generation:** 1,560 Core Banking + 975 Credit Card + 580 Loan System = 3,115 customer source records + 6,841 transactions (9,956 total rows) -> 1,762 Golden Records.

## 3. Deployment Checklist
- [x] GitHub repository created and pushed (`https://github.com/SubhamKumarSingh2114/customer-360`)
- [x] Neon PostgreSQL database created (`customer-360` / `neondb`)
- [x] `render.yaml` and `backend/runtime.txt` (`python-3.11.9`) configured and pushed
- [x] `frontend/vercel.json` SPA routing configured and pushed
- [ ] Render Web Service live URL verified (requires `DATABASE_URL` env var in Render & deploy completion)
- [ ] Vercel frontend deployed (requires `vercel login` or importing repo on `vercel.com` with `VITE_API_URL`)
- [ ] End-to-end live URL verification
