# VLPR-TVD — Vehicle License Plate Recognition & Traffic Violation Detection

This project has three parts that work together:

```
VLPR-TVD/
├─ backend-final/    Django + DRF API  (DB, owner registry, email, AI ingestion)
├─ frontend-final/   React + Vite + Tailwind web app
├─ ai-final/         YOLOv8 + EasyOCR inference module (vendored into backend too)
├─ docs/             schema/ERD, API, deployment, bug-fix & testing reports
├─ VLPR-TVD.code-workspace   ← open THIS in VS Code (loads all 3 at once)
├─ start.sh          one-command launch (macOS / Linux)
└─ start.bat         one-command launch (Windows)
```

## Fastest way to run it

### 1. Open in VS Code
Open the folder in VS Code, then open `VLPR-TVD.code-workspace`
(File ▸ Open Workspace from File…). All three projects appear in the sidebar.

### 2. Start everything (one command)

**Windows** — in the VS Code terminal:
```bat
start.bat
```

**macOS / Linux**:
```bash
./start.sh
```

The script will, on first run: create the Python virtualenv, install backend
deps, copy `.env`, run migrations, then install frontend deps and start both
servers.

When it finishes you'll have:
- Web app  → http://localhost:5173
- API      → http://127.0.0.1:8000/api/
- Admin    → http://127.0.0.1:8000/admin/

Stop with Ctrl+C (macOS/Linux) or by closing the two windows (Windows).

### 3. Create an admin login (first run only)
In a new terminal:
```bash
cd backend-final
# Windows: .venv\Scripts\activate     macOS/Linux: source .venv/bin/activate
python manage.py createsuperuser
```
Use it on the Login page's **Admin** tab, or at `/admin/`.

## Manual run (if you prefer separate terminals)

Backend:
```bash
cd backend-final
python -m venv .venv && source .venv/bin/activate   # Win: .venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env        # macOS/Linux: cp .env.example .env
python manage.py migrate
python manage.py runserver
```
Frontend:
```bash
cd frontend-final
npm install
npm run dev
```

## Using the app
- **Public users**: go to "Check Challan" (or Login ▸ Check My Challan) and enter
  the registered **email + plate number** to see violations. No password/signup.
- **Admins**: Login ▸ Admin tab (username/password) → dashboard, live detection,
  records. Register vehicle owners under `/admin/` → Vehicle owners, or via the
  `/api/owners/` API.

## AI inference (optional, heavy)
The web app runs without the CV stack. To enable real image analysis on
`/api/analyze/`, install the AI libs into the backend venv and add the model
weights (`yolov8n.pt`, `models/helmet.pt`, `models/license_plate.pt`) in
`backend-final/ai/`:
```bash
cd backend-final && source .venv/bin/activate
pip install -r ../ai-final/requirements.txt
```

## Email
Defaults to console output (emails print in the API terminal). For real sending,
edit `backend-final/.env`: set `EMAIL_BACKEND` to the smtp backend and fill the
SMTP vars. See `docs/ENV_VARS.md`.

## Tests
```bash
cd backend-final && python manage.py test core
```

See `docs/` for full API, schema/ERD, deployment, bug-fix and testing reports.
