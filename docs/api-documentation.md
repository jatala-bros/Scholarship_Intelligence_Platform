# API overview

Interactive OpenAPI documentation is available at `http://localhost:8000/docs` when the backend is running.

All application routes are prefixed with `/api/v1`.

| Area | Endpoint | Purpose |
|---|---|---|
| Auth | `POST /auth/register` | Create student account |
| Auth | `POST /auth/verify-email` | Verify email token |
| Auth | `POST /auth/login`, `/auth/logout`, `/auth/me` | Session lifecycle |
| Auth | `POST /auth/password-reset/request`, `/confirm` | Password reset flow |
| Profile | `GET/PUT /profile` | Read/update own academic profile |
| Scholarships | `GET /scholarships` | Search/filter/paginate published and demo records |
| Scholarships | `GET /scholarships/{id}` | Opportunity details |
| Scholarships | `POST/PUT/DELETE /scholarships` | Admin create/update/archive |
| Scholarships | `POST/DELETE /scholarships/{id}/save` | Save/unsave |
| Scholarships | `GET /scholarships/saved/list` | Current user's saved opportunities |
| Eligibility | `POST /eligibility/assess` | Deterministic assessment |
| Applications | `GET/POST /applications` | List/create own tracker items |
| Applications | `PATCH/DELETE /applications/{id}` | Update/remove own tracker item |
| Notifications | `GET /notifications` | Own notifications |
| Notifications | `POST /notifications/{id}/read` | Mark own notification read |
| Assistant | `POST /assistant/draft` | Create editable application draft |
| Dashboard | `GET /dashboard` | Student summary metrics |
| Admin | `GET /admin/stats`, `/users` | Admin-only statistics and user list |
| Admin | `PATCH /admin/users/{id}/active` | Enable/disable account |

The API uses JSON payloads. The OpenAPI schema is the authoritative source for field constraints and response models.