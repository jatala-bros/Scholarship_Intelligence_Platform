# Architecture

## System overview

```mermaid
flowchart LR
  Browser[Next.js + TypeScript UI] -->|HTTPS / JSON| API[FastAPI]
  API --> DB[(PostgreSQL)]
  API --> AI[Optional LLM provider]
  API --> Redis[(Redis broker)]
  Worker[Celery worker + beat] --> Redis
  Worker --> DB
  Admin[Administrator] --> UI
  Student[Student] --> UI
```

## Trust boundaries

- Frontend code never contains the AI provider key or database credentials.
- The API validates payloads with Pydantic and checks ownership on student-owned records.
- Admin mutations depend on the `admin` role on the server; hiding admin UI links is not an authorization control.
- Access JWTs are issued in HttpOnly cookies. The API also accepts bearer tokens for API tooling and integration tests.
- AI requests are sent only when the student explicitly checks the consent control and an API key is configured. Without this, a local template is returned and labeled as such.
- Eligibility is computed by deterministic Python comparisons. The LLM is not consulted to decide eligibility.

## Data lifecycle

1. Admin creates a scholarship record. New records are pending and not public.
2. Admin reviews the official source and marks the listing verified.
3. Public discovery displays verified records plus clearly labeled synthetic demo records.
4. A student profile is compared with stored scholarship criteria by the rule engine.
5. The student saves opportunities and tracks application progress.
6. Celery periodically creates reminders for personal application deadlines within seven days.

## Scale-up path

Move file attachments to an S3-compatible object store, add provider-specific verified ingestion adapters, introduce PostgreSQL full-text/pgvector search, and move reminder scheduling to a managed queue if volume requires it. These are extension points, not claims about currently shipped features.