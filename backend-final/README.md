# VLPR-TVD Backend (Django + DRF)

REST API for vehicle-owner registration, AI violation ingestion, automated
email challans, and the public email+plate challan lookup.

## Quick start

```bash
cd backend-final
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env          # a dev .env is already included (console email + sqlite)
python manage.py migrate
python manage.py createsuperuser      # for admin/staff login + /admin
python manage.py runserver
```

API base: `http://127.0.0.1:8000/api/`  ·  Admin: `http://127.0.0.1:8000/admin/`

## Running tests

```bash
python manage.py test core
```

## Key endpoints

| Method | Path | Auth | Purpose |
|--------|------|------|---------|
| POST | `/api/owners/` | admin | Create vehicle owner (CRUD viewset) |
| GET/PUT/PATCH/DELETE | `/api/owners/{id}/` | admin | Manage owner |
| POST | `/api/auth/lookup/` | public | Email + plate verification → challans |
| POST | `/api/analyze/` | staff | Upload frame → AI detect → store + email |
| POST | `/api/detections/` | staff | Manual violation create |
| POST | `/api/auth/login/` | public | Admin/staff password login (JWT) |

See `../docs/API.md` for full request/response details.

## Email
Set SMTP vars in `.env` and switch `EMAIL_BACKEND` to the smtp backend.
Any provider works (provider-agnostic). Users can reply to `SUPPORT_REPLY_TO`.

## Notes
- The `ai/` folder is a vendored copy of the AI module so `views_ai.py` can
  import `ai.infer.analyze_image`. Keep it in sync with `ai-final/`.
- Duplicate-violation protection lives in `core/violation_service.py`.
