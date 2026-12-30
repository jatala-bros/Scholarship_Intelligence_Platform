# Database schema

- **users**: email, password hash, role, activation and verification state.
- **student_profiles**: optional education, nationality, CGPA, language, preferences, and career details; one profile per user.
- **scholarships**: provider, country, degree and eligibility criteria, funding, dates, documents, official URLs, status, verification metadata, demo marker.
- **saved_scholarships**: many-to-many user bookmarks with a unique `(user_id, scholarship_id)` constraint.
- **applications**: student-owned tracker item, status, personal deadline, submission date, and notes.
- **notifications**: student-owned reminders and read state.

See `backend/app/models/entities.py` for canonical column types, indexes, relationships, and constraints. Migrations are maintained under `backend/alembic/`.