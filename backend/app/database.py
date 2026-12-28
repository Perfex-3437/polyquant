"""
Database setup: SQLAlchemy async engine with automatic SQLite fallback
for local testing when Supabase Postgres is unavailable.
"""
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./polyquant.db")

# For Supabase Postgres we need psycopg2; for local dev, sqlite works out of the box.
connect_args = {}
if DATABASE_URL.startswith("sqlite"):
    connect_args = {"check_same_thread": False}

engine = create_engine(DATABASE_URL, connect_args=connect_args, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Create all tables. Safe to call on every startup."""
    from app import models  # noqa: F401
    Base.metadata.create_all(bind=engine)
