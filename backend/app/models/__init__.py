"""ORM model package.

Re-exports every SQLAlchemy entity so that ``from app.models import User``
works and ``import app.models`` registers all tables on ``Base.metadata``
(for Alembic autogenerate and ``create_all``).
"""

from app.models.entities import (
    Application,
    Notification,
    SavedScholarship,
    Scholarship,
    StudentProfile,
    User,
)

__all__ = [
    "Application",
    "Notification",
    "SavedScholarship",
    "Scholarship",
    "StudentProfile",
    "User",
]
