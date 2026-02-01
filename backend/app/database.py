"""
Database setup: SQLAlchemy engine, session, and base.
SQLite for MVP; switch DATABASE_URL for PostgreSQL when scaling.
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from .config import get_settings

settings = get_settings()
engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in settings.DATABASE_URL else {},
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    """Dependency: yield DB session and close after request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
