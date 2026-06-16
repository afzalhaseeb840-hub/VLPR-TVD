# Modified / New File List

## backend-final
**New files**
- `core/owner_views.py` — VehicleOwner CRUD viewset + email/plate lookup (Tasks 1, 3)
- `core/notifications.py` — violation email service: HTML, attach, retry, reply-to (Task 2)
- `core/violation_service.py` — deduplicated violation creation (Task 4)
- `core/migrations/0005_vehicleowner_violation_image_hash_and_more.py`
- `README.md`

**Modified files**
- `core/models.py` — added `VehicleOwner`; added `Violation.image_hash` + index
- `core/serializers.py` — `VehicleOwnerSerializer`, `OwnerLookupSerializer`
- `core/admin.py` — registered `VehicleOwner`
- `core/urls.py` — wired `owners/` router + `auth/lookup/`
- `core/views_ai.py` — dedup service + image hash + auto-email; lazy AI import
- `core/api.py` — manual detection routed through dedup service + email
- `config/settings.py` — email/notification/cooldown env vars + LOGGING
- `ai/infer.py` — duplicate-violation fix (vendored copy, mirrors ai-final)
- `.env.example` — full variable set (and `.env` sanitized: secret removed)

## ai-final
**Modified**
- `infer.py` — `_detect_base` NMS dedupe + `analyze_image` violation collapse (Task 4)

**New**
- `requirements.txt`, `.env.example`, `README.md`

## frontend-final
**New**
- `README.md`, `.env.example`

**Modified**
- `src/api.js` — added `lookupChallan()`
- `src/Pages/Login.jsx` — email+plate "Violation Check" tab + admin password tab
- `src/Pages/CheckChallan.jsx` — email+plate inline lookup with challan cards
- `src/App.jsx` — removed Register route; `/register` → `/login` redirect
- `src/Components/Navbar.jsx` — removed Sign Up link

**Removed**
- `src/Pages/Register.jsx`

## docs (new)
SCHEMA_AND_ERD.md · API.md · ENV_VARS.md · DEPLOYMENT.md · BUGFIX_REPORT.md ·
TESTING_REPORT.md · MODIFIED_FILES.md · WORKFLOW.md
