# LandGuard AI deployment guide

## Architecture audited

- `frontend/`: React 18 + Vite + Axios. The UI has applicant and officer portals, upload/processing flows, verification dashboards, history, notifications, demo scenarios, and PDF download actions.
- `backend/`: Flask application factory with SQLAlchemy models, route blueprints, document extraction/verification orchestration, risk scoring, notifications, and ReportLab PDF generation.
- Local development uses SQLite. Production uses PostgreSQL through `DATABASE_URL`.

## Local setup

### Backend

```powershell
cd D:\Landdoc-verification-main\backend
Copy-Item .env.example .env
& "C:\Program Files\Python314\python.exe" -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

Set a unique `SECRET_KEY` and, for local demo officer provisioning, a private `DEMO_OFFICER_PASSWORD` in the ignored `backend/.env` file. The repository supplies no signing key or demo password.

### Frontend

```powershell
cd D:\Landdoc-verification-main\frontend
Copy-Item .env.example .env.local
npm install
npm run dev
```

The frontend fallback API is `http://127.0.0.1:5000/api`; set `VITE_API_BASE_URL` in `.env.local` to override it.

## Production environment

Backend Render variables:

```text
FLASK_ENV=production
SECRET_KEY=<long-random-secret>
DATABASE_URL=<Render PostgreSQL internal/external URL>
CORS_ORIGINS=https://<your-vercel-project>.vercel.app
DATA_DIR=/opt/render/project/src/backend/data
UPLOAD_FOLDER=/opt/render/project/src/backend/data/uploads
PDF_OUTPUT_FOLDER=/opt/render/project/src/backend/data/generated_pdfs
STORAGE_BACKEND=local
AUTO_CREATE_SCHEMA=false
AUTO_MIGRATE=true
ALLOW_DEMO_AUTH=false
DEFAULT_OFFICER_ID=<provisioned officer id>
DEFAULT_OFFICER_PASSWORD=<private officer bootstrap password>
```

Do not expose backend secrets through `VITE_*` variables. The Vercel variable is only:

```text
VITE_API_BASE_URL=https://<your-render-service>.onrender.com/api
```

Render settings are also represented in `render.yaml`: root directory `backend`, build command `pip install -r requirements.txt`, and start command `gunicorn app:app --bind 0.0.0.0:$PORT`.

## Database migrations

For a fresh production database, Render uses `AUTO_CREATE_SCHEMA=false` and `AUTO_MIGRATE=true` and applies the checked-in migration before Gunicorn starts. To run the same migration manually from the backend directory:

```powershell
$env:AUTO_CREATE_SCHEMA="false"
$env:AUTO_MIGRATE="false"
flask --app app db upgrade
```

When models change:

```powershell
flask --app app db migrate -m "Describe schema change"
flask --app app db upgrade
```

Local `.env.example` keeps `AUTO_CREATE_SCHEMA=true` and `AUTO_MIGRATE=false` for the legacy SQLite first-boot fallback. Do not combine that setting with `flask db upgrade` on the same fresh database, because the fallback creates tables before Alembic runs. For an existing pre-migration database, take a backup and inspect the schema before stamping or upgrading; never delete production data to resolve a migration issue.

## Storage and verification limitations

- Uploaded files and generated PDFs are stored under `DATA_DIR` and are not served as public static files. `render.yaml` attaches a persistent disk at that path; if you move to object storage, use a private bucket and signed backend-only access rather than public URLs.
- Uploads are capped, extension/signature checked, renamed with UUIDs, and their internal server paths are not returned in API JSON.
- Text-based PDFs are parsed with PyPDF2. Scanned PDFs and images require an OCR engine such as Tesseract plus a PDF/image rasterization layer; the verifier now returns an OCR/manual-review failure instead of marking an empty extraction as verified.

## GitHub and deployment checklist

```powershell
cd D:\Landdoc-verification-main
git init
git status
git add .
git status
git commit -m "Prepare LandGuard AI for Vercel and Render deployment"
git branch -M main
git remote add origin https://github.com/<account>/<repository>.git
git push -u origin main
```

Inspect the second `git status` before committing. `.env`, databases, node modules, build output, uploads, and generated PDFs are ignored; only `.env.example` files are intended to be published.
