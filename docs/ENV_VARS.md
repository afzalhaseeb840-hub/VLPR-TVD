# Environment Variables

## Backend (`backend-final/.env`)
| Var | Default | Purpose |
|-----|---------|---------|
| SECRET_KEY | dev value | Django secret (set a strong value in prod) |
| DEBUG | True | Debug mode |
| ALLOWED_HOSTS | localhost,127.0.0.1 | Comma list |
| LOG_LEVEL | INFO | Logging level |
| DB_ENGINE | sqlite | `sqlite` or `postgresql` |
| DB_NAME/USER/PASSWORD/HOST/PORT | — | Postgres settings |
| CORS_ALLOWED_ORIGINS | localhost:5173 | Frontend origins |
| EMAIL_BACKEND | console | `...smtp.EmailBackend` for real send |
| EMAIL_HOST/PORT/USE_TLS | smtp.example.com/587/True | SMTP server |
| EMAIL_HOST_USER / EMAIL_HOST_PASSWORD | — | SMTP credentials |
| DEFAULT_FROM_EMAIL | no-reply@... | From address |
| SUPPORT_REPLY_TO | support@... | Reply-to for support (Task 2) |
| CONTACT_TEAM_EMAIL | support@... | Contact-form recipient |
| NOTIFY_ON_DETECTION | True | Auto-email on each new violation |
| EMAIL_MAX_RETRIES | 3 | Email retry attempts |
| EMAIL_RETRY_DELAY | 2 | Base seconds between retries (linear backoff) |
| VIOLATION_COOLDOWN_SECONDS | 30 | Duplicate-suppression window (Task 4) |

## Frontend (`frontend-final/.env`)
| Var | Default | Purpose |
|-----|---------|---------|
| VITE_API_BASE | http://127.0.0.1:8000 | Backend base URL |

## AI (`ai-final/.env`, optional)
| Var | Default | Purpose |
|-----|---------|---------|
| HELMET_CONF_THRESHOLD | 0.35 | Helmet detection threshold |
