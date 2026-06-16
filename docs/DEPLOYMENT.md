# Deployment Guide

Three independently runnable folders: `backend-final`, `frontend-final`, `ai-final`.
The backend vendors a copy of the AI module under `backend-final/ai/`, so for a
standard deployment you run **backend** (which performs inference) + **frontend**.
`ai-final` is the standalone AI package (training + webcam demo + shared `infer.py`).

## 1. Backend (Django API)
```bash
cd backend-final
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env            # edit for prod: SECRET_KEY, DB, SMTP
python manage.py migrate
python manage.py createsuperuser
# dev:
python manage.py runserver 0.0.0.0:8000
# prod:
pip install gunicorn
gunicorn config.wsgi:application --bind 0.0.0.0:8000
```
Place model weights in `backend-final/ai/` and `backend-final/ai/models/`
(`yolov8n.pt`, `helmet.pt`, `license_plate.pt`, optional `seatbelt.pt`).
Install the AI runtime libs too: `pip install -r ../ai-final/requirements.txt`.

### Production switches
- `DEBUG=False`, real `SECRET_KEY`, set `ALLOWED_HOSTS`.
- `DB_ENGINE=postgresql` + DB_* vars.
- `EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend` + SMTP creds.
- `python manage.py collectstatic` and serve `/media` + `/static` via Nginx.

## 2. Frontend (React)
```bash
cd frontend-final
npm install
echo "VITE_API_BASE=https://api.yourdomain.com" > .env
npm run build           # outputs dist/  -> serve via Nginx / static host
```

## 3. AI (standalone, optional)
```bash
cd ai-final
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python main.py          # webcam demo
```

## Suggested topology
- Nginx reverse proxy → gunicorn (API) and static frontend `dist/`.
- Postgres for the database.
- Any SMTP provider for email (provider-agnostic).
