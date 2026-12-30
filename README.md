# Scholarship Intelligence Platform

A full-stack scholarship discovery and application-management workspace, designed first for Pakistani university students and structured for future international expansion.

> **Data integrity note:** this repository includes synthetic demonstration listings only. They are deliberately marked `DEMO` and unverified. No real scholarship, award amount, deadline, or eligibility rule is asserted by those records. Administrators must verify original provider information before publishing a real opportunity.

## Features implemented

- Student registration, login/logout, email verification, and password-reset token flow.
- Argon2 password hashing, short-lived signed access tokens, HttpOnly cookies, CORS configuration, and per-process rate limits on sensitive endpoints.
- Student academic profiles with nullable fields so unknown information remains distinct from a negative answer.
- Scholarship directory with keyword search, country/degree/field/funding/deadline filters, sorting, pagination, source links, verification status, and demo labels.
- Admin-only create, update, verify, archive, and user management endpoints.
- Deterministic Python eligibility engine that returns `eligible`, `potentially_eligible`, `ineligible`, or `insufficient_information` plus per-criterion evidence.
- Scholarship bookmarks and student-owned application tracker with status, notes, submission date, and personal deadlines.
- Celery/Redis daily reminder task for personal deadlines in the next seven days.
- Application writing assistant with student-controlled external-AI consent, provider abstraction, a local template fallback, editable drafts, and `.txt` export.
- FastAPI OpenAPI docs, SQLAlchemy models, Alembic migration, tests, Docker Compose, CI workflow, and architecture documentation.
- Responsive Next.js app with landing page, dashboard, discovery, details, eligibility report, saved list, tracker, profile, notifications, assistant, and admin console.

## Current limitations (read before deployment)

- The project ships no verified scholarship feed. Public real-world records must be added and checked by an administrator or a documented ingestion adapter.
- SMTP is supported through environment variables, but a production SMTP account must be configured to deliver verification and password-reset email. Local development exposes short-lived test tokens instead.
- The AI feature supports OpenAI-compatible chat-completions endpoints. Configure a provider key and model; without one, the app returns a clearly labeled local writing template, not an AI result.
- The reminder worker currently covers student-set personal deadlines, and automatically expires dated active listings each day; configurable notification preferences are not included. The built-in rate limiter is per-process, so a multi-instance deployment should move it to a shared Redis implementation.
- The first implementation exports drafts as editable text files; PDF/DOCX export and document uploads are not included.
- Semantic/pgvector search, automated source scraping, deduplication pipeline, email notification preferences, incorrect-information reporting, and production object storage are future work.
- Automated tests cover core authentication/profile behavior, scholarship visibility, and deterministic eligibility cases. A real external-provider end-to-end deployment test still requires configured services and secrets.

## Technology stack

| Layer | Technology |
|---|---|
| Frontend | Next.js 16.5.2, React 19, TypeScript |
| Styling | Tailwind CSS 4 + responsive component styles |
| API | Python 3.12+, FastAPI 0.170.7, Pydantic |
| Database | PostgreSQL 16 (SQLite supported for local tests) |
| ORM / migrations | SQLAlchemy 2.x, Alembic |
| Authentication | Argon2 password hashing, signed JWT, HttpOnly cookie |
| AI | OpenAI-compatible provider adapter with explicit consent |
| Jobs | Celery + Redis |
| Testing | Pytest, Vitest, TypeScript, ESLint |
| Operations | Docker Compose, GitHub Actions |

## Prerequisites

- Git
- Python 3.12 or newer
- Node.js 22 LTS and npm
- Docker Desktop with Docker Compose plugin (for the all-in-one setup)
- Optional: SMTP credentials and an OpenAI-compatible API key

## Quick start with Docker

1. Clone the repository and enter its folder:

   ```bash
   git clone https://github.com/jatala-bros/Scholarship_Intelligence_Platform.git
   cd Scholarship_Intelligence_Platform
   ```

2. Copy environment examples and set a new secret:

   ```bash
   cp .env.example .env
   ```

   On Windows PowerShell:

   ```powershell
   Copy-Item .env.example .env
   ```

3. Set `SECRET_KEY` to a long random value in `.env`. Add SMTP and AI credentials only when you have configured providers.
4. Start the services:

   ```bash
   docker compose up --build
   ```

5. Open:
   - Frontend: `http://localhost:3000`
   - API health: `http://localhost:8000/health`
   - Swagger UI: `http://localhost:8000/docs`

6. Load synthetic sample records in a second terminal:

   ```bash
   docker compose exec backend python scripts_seed_demo.py
   ```

   Alternatively, with a local backend setup use `python scripts/seed_demo.py` from the repository root. The seed command prints how many synthetic records it inserted.

7. Create an administrator (replace the sample values; use a unique password of at least 14 characters):

   ```bash
   docker compose exec backend python scripts_create_admin.py --email admin@example.com --name "Platform Admin" --password "Use-A-Unique-Long-Secret!2026"
   ```

   This command creates the admin directly in the database and marks the email verified. Do not put production credentials in shell history; use a secure secret-injection method.

## Local development without Docker

### 1. Configure PostgreSQL or SQLite

The backend supports SQLite for a quick local run. From the repository root:

```powershell
Copy-Item .env.example .env
```

Change `DATABASE_URL` to `sqlite:///./scholarship_intelligence.db` and set `AUTO_CREATE_TABLES=true`, or run PostgreSQL and keep the PostgreSQL URL with `AUTO_CREATE_TABLES=false`.

### 2. Start backend (Windows PowerShell)

```powershell
cd backend
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

For Linux/macOS:

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

### 3. Start frontend

In a second terminal:

```powershell
cd frontend
Copy-Item .env.example .env.local
npm install
npm run dev
```

Then visit `http://localhost:3000`.

### 4. Seed demo records and create an administrator

From repository root with the backend virtual environment active:

```bash
python scripts/seed_demo.py
```

From the `backend` directory:

```bash
python scripts_create_admin.py --email admin@example.com --name "Platform Admin" --password "Use-A-Unique-Long-Secret!2026"
```

## Environment variables

| Variable | Purpose |
|---|---|
| `APP_ENV` | `development`, `test`, or `production`; affects cookie security and dev-token exposure |
| `SECRET_KEY` | JWT signing secret; must be unique and secret in production |
| `DATABASE_URL` | SQLAlchemy URL (`postgresql+psycopg://...` or `sqlite:///...`) |
| `CORS_ORIGINS` | Comma-separated allowed frontend origins |
| `FRONTEND_URL` | Canonical frontend origin for links/integrations |
| `AUTO_CREATE_TABLES` | Create missing tables at startup; use migrations and set false in production |
| `REQUIRE_EMAIL_VERIFICATION` | Require verified email before login |
| `EXPOSE_DEV_TOKENS` | Return verification/reset tokens in non-production mode only |
| `ACCESS_TOKEN_MINUTES` | Access token lifetime |
| `RATE_LIMIT` | Login, registration, and reset-request limit per client IP |
| `SMTP_HOST`, `SMTP_PORT`, `SMTP_USERNAME`, `SMTP_PASSWORD`, `SMTP_FROM_EMAIL`, `SMTP_STARTTLS` | Transactional email configuration |
| `AI_API_KEY`, `AI_BASE_URL`, `AI_MODEL`, `AI_TIMEOUT_SECONDS` | Optional OpenAI-compatible provider configuration |
| `REDIS_URL` | Celery broker/backend URL |

Never commit `.env`, SMTP passwords, database credentials, or AI provider keys.

## Administrator setup

Create the first administrator using `backend/scripts_create_admin.py` as shown above. Admin routes always enforce the role on the backend. A role label or hidden menu in the frontend is not an authorization mechanism.

## Database migrations and backups

- Apply migrations: `cd backend && alembic upgrade head`.
- Generate a migration after changing SQLAlchemy models: `alembic revision --autogenerate -m "describe change"`; review the migration before applying.
- SQLite local database: back up the `.db` file after cleanly stopping the API.
- PostgreSQL: use `pg_dump` regularly and test restore procedures. Example: `pg_dump "$DATABASE_URL" > scholarship_backup.sql` (for production, use a properly secured secret and backup destination).
- Restore into a separate environment first and verify migrations and application behavior before replacing production data.

## Background reminders

The Celery worker is included in Docker Compose. It checks each day for non-final applications with a personal deadline in the next seven days, then creates a notification once per day per matching reminder title. Start it manually in local development with:

```bash
cd backend
celery -A app.worker.celery_app worker --beat --loglevel=info
```

## AI configuration and privacy

The writing assistant sends personal profile facts, student-provided notes, and the selected scholarship metadata to the configured provider only when the student checks the external-AI consent control. Without consent or without a provider key, the server generates a local template and labels it `local-template`. The eligibility engine never delegates decisions to an LLM. Review generated drafts carefully and do not submit invented claims.

## Tests and quality checks

Backend:

```bash
cd backend
python -m pytest
ruff check app tests
```

Frontend:

```bash
cd frontend
npm install
npm run typecheck
npm run lint
npm test
npm run build
```

The GitHub Actions workflow runs these checks on pushes and pull requests to `main`.

## Deployment checklist

- [ ] Set `APP_ENV=production`, a unique `SECRET_KEY`, and `EXPOSE_DEV_TOKENS=false`.
- [ ] Configure SMTP, test real email verification and password reset end-to-end.
- [ ] Configure PostgreSQL backups and migration execution.
- [ ] Restrict CORS to the production frontend origin and use HTTPS.
- [ ] Configure AI provider only after privacy review and consent wording review.
- [ ] Configure Redis persistence/availability and monitor Celery worker failures.
- [ ] Add a verified scholarship review and update process before inviting students.
- [ ] Add production logging, alerting, a secrets manager, and object storage before accepting document uploads.

## Troubleshooting

- **CORS errors:** make sure `CORS_ORIGINS` exactly matches the frontend origin and that cookies are sent with `credentials: include`.
- **401/403 on private pages:** sign in; if email verification is required, verify your email first. In local mode the token appears in the registration response.
- **No scholarships listed:** run the demo seed script or add a pending listing through the admin console, then verify its official source.
- **AI returns a local template:** configure `AI_API_KEY` and provider URL, then explicitly consent in the assistant screen.
- **Reminders do not appear:** ensure Redis and the Celery beat worker are running; reminders currently use personal application deadlines.
- **Migration errors:** verify `DATABASE_URL`, then run `alembic current` and inspect the migration chain before retrying.

## Project structure

```text
.
├── backend/
│   ├── app/{api,ai,core,models,schemas,services}/
│   ├── alembic/versions/
│   ├── tests/
│   └── requirements.txt
├── frontend/
│   ├── app/ (landing, auth, dashboard, discovery, tracker, admin)
│   ├── components/
│   └── lib/
├── docs/ (architecture, workflows, API, schema)
├── scripts/ (demo seed)
├── .github/workflows/ci.yml
├── docker-compose.yml
└── README.md
```

## License

MIT. See [LICENSE](LICENSE).