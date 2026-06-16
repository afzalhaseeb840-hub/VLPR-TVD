# Testing Report

Environment: Django 5.0.14, DRF, SQLite test DB, locmem email backend.
Command: `python manage.py test core`

## Result: 15 / 15 PASSED ✓

| Area | Test | Verifies | Result |
|------|------|----------|--------|
| DB / CRUD (Task 1) | test_create_owner | Create + plate/email normalisation | ✓ |
| | test_duplicate_plate_rejected | Plate uniqueness | ✓ |
| | test_duplicate_email_rejected | Email uniqueness (1 plate ↔ 1 email) | ✓ |
| | test_invalid_email_rejected | Email format validation | ✓ |
| | test_update_and_delete | PATCH + DELETE | ✓ |
| | test_crud_requires_admin | Owner CRUD locked to admins | ✓ |
| Lookup (Task 3) | test_match_returns_violations | Email+plate match returns challans (case-insensitive) | ✓ |
| | test_no_match | Wrong pair → 401 generic error | ✓ |
| | test_suspended_blocked | Suspended registration → 403 | ✓ |
| Email (Task 2) | test_email_sent_to_owner | HTML email sent, reply-to set, owner addressed | ✓ |
| | test_no_owner_skips | Unregistered plate → no email | ✓ |
| Dedup (Task 4) | test_same_image_hash_suppressed | Identical frame → one row | ✓ |
| | test_cooldown_suppresses_same_plate_type | Repeat within window → one row | ✓ |
| | test_different_type_not_suppressed | Different violation type → kept | ✓ |
| Integration (Task 4/5) | test_duplicate_results_collapse | AI returns 2 identical → 1 violation via /analyze/ | ✓ |

## Manual / build verification
- `python manage.py makemigrations` + `migrate` — clean, no pending changes.
- `python manage.py check` — 0 issues.
- Frontend `npm run build` — succeeds (Vite production build).

## Coverage by checklist
✓ Login (admin password + user email/plate lookup)
✓ Email notification works (sent, retry path, reply-to)
✓ Plate lookup works
✓ Challan retrieval works
✓ Duplicate violation bug fixed
✓ Frontend builds against backend API contract
✓ AI→backend contract exercised via mocked analyze_image

## Not exercised in this environment
Full YOLO/EasyOCR inference (requires GPU-class libs + model weights). The AI
contract is covered by mocking `analyze_image`; run real-image tests on a host
with `ai-final/requirements.txt` installed and the `.pt` weights present.
