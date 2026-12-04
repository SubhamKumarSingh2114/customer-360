# Cloud Deployment Guide (Neon + Render + Vercel)

## 1. Push to GitHub
```bash
cd customer-360
git branch -M main
git remote add origin https://github.com/<your-username>/customer-360.git
git push -u origin main
```

## 2. Provision PostgreSQL (Neon)
1. Create a free project at https://neon.tech.
2. Copy the PostgreSQL connection string (`postgresql://...`).
3. Replace `postgresql://` with `postgresql+psycopg2://` for SQLAlchemy.
4. Seed the cloud database from your local machine:
   ```bash
   cd customer-360/backend
   set DATABASE_URL=postgresql+psycopg2://<your-neon-url>
   .\.venv\Scripts\python.exe -m app.services.seed_data
   ```

## 3. Deploy FastAPI Backend (Render)
1. Go to https://render.com -> **New +** -> **Blueprint** (or **Web Service**) and connect your GitHub repo.
2. `render.yaml` is already configured with:
   - Root Directory: `backend`
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   - Health Check Path: `/health`
3. Set `DATABASE_URL` and `CORS_ORIGINS` in Render Environment Variables.
4. Verify `https://<your-backend>.onrender.com/docs` loads Swagger UI.

## 4. Deploy React Frontend (Vercel)
1. Go to https://vercel.com -> **Add New Project** -> import your GitHub repo.
2. Set **Root Directory** to `frontend`.
3. Add Environment Variable:
   - `VITE_API_URL` = `https://<your-backend>.onrender.com/api`
4. Deploy. `frontend/vercel.json` handles SPA routing.
5. Update `CORS_ORIGINS` on Render to include your `https://<your-frontend>.vercel.app` URL.
