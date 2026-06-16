# API Documentation

Base URL: `http://127.0.0.1:8000/api`
Auth: JWT Bearer for staff/admin endpoints; public endpoints noted below.

## Vehicle Owners (Task 1) — admin only

### List / filter
`GET /owners/?plate=ABC-123&email=a@x.com&status=active`

### Create
`POST /owners/`
```json
{ "user_name": "Ali Khan", "email": "ali@example.com",
  "plate_number": "ABC-123", "status": "active", "phone": "" }
```
`201` → owner object. Errors `400`:
- `{"plate_number": ["This plate number is already registered."]}`
- `{"email": ["This email is already linked to a registered vehicle."]}`
- `{"email": ["Enter a valid email address."]}`

### Retrieve / Update / Delete
`GET|PUT|PATCH|DELETE /owners/{id}/`

## Public challan lookup (Task 3)
`POST /auth/lookup/` (no auth)
```json
{ "email": "ali@example.com", "plate_number": "ABC-123" }
```
Success `200`:
```json
{
  "owner": { "id": 1, "user_name": "Ali Khan", "email": "ali@example.com",
             "plate_number": "ABC-123", "status": "active", "registration_date": "..." },
  "count": 2,
  "violations": [ { "id": 12, "violation_type": "no_helmet", "fine_amount": "500.00",
                    "status": "stored", "vehicle_plate": "ABC-123",
                    "evidence_url": "/media/violations/x.jpg", "created_at": "..." } ]
}
```
`401` → `{"detail": "No matching registered vehicle found. ..."}`
`403` → registration inactive/suspended.

## AI analyze (Task 2 + 4) — staff
`POST /analyze/` (multipart: `image`, `camera_name`, `location`)
- Runs the AI pipeline, stores **deduplicated** violations, and emails the
  registered owner of each new violation.
- Response `201` (created) / `200` (nothing new):
```json
{ "violations": [ ... ], "emails": [ {"sent": true, "to": "ali@example.com", "attempts": 1} ],
  "debug": { ... } }
```

## Manual detection (Task 2 + 4) — staff
`POST /detections/`
```json
{ "plate_number": "ABC-123", "violation_type": "no_helmet",
  "fine_amount": 500, "location": "Main St", "evidence_url": "/media/violations/x.jpg" }
```
Returns the violation plus `"duplicate": false` and an `"email"` result block.

## Auth — admin/staff password login
`POST /auth/login/` → `{ "access", "refresh", "user" }`
`POST /auth/refresh/` → `{ "access" }`
`GET  /auth/me/` (Bearer) → current user

## Other
`GET /violations/`, `/vehicles/`, `/cameras/`, `/stats/` — standard CRUD/stats
(staff see all; normal users see only their vehicles' violations).
