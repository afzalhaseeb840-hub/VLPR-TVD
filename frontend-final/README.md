# VLPR-TVD Frontend (React + Vite + Tailwind)

## Setup
```bash
cd frontend-final
npm install
cp .env.example .env     # set VITE_API_BASE if backend isn't on :8000
npm run dev              # http://localhost:5173
npm run build            # production build -> dist/
```

## Auth model (Task 3)
- **Users** verify ownership with **email + plate number** on the Login page
  ("Check My Challan" tab) and on `/check-challan`. No password, no signup.
- **Admins/staff** still sign in with username/password ("Admin" tab) → JWT.
- The registration page has been removed; `/register` redirects to `/login`.
