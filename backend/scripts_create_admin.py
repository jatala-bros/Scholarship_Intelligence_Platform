import argparse
from sqlalchemy import select
from app.core.database import Base, engine, SessionLocal
from app.core.security import hash_password
from app.models import User, StudentProfile

parser = argparse.ArgumentParser(description="Create the first administrator account")
parser.add_argument("--email", required=True)
parser.add_argument("--name", required=True)
parser.add_argument("--password", required=True)
args = parser.parse_args()
if len(args.password) < 14:
    raise SystemExit("Use an administrator password of at least 14 characters")
Base.metadata.create_all(bind=engine)
with SessionLocal() as db:
    if db.scalar(select(User).where(User.email == args.email.lower())):
        raise SystemExit("An account with this email already exists")
    user = User(email=args.email.lower(), full_name=args.name, password_hash=hash_password(args.password), role="admin", is_email_verified=True)
    db.add(user); db.flush(); db.add(StudentProfile(user_id=user.id)); db.commit()
    print(f"Administrator created: {user.email} (id={user.id})")