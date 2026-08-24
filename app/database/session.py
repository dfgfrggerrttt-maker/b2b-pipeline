"""Database session"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from typing import Generator

from app.core.config import settings

engine_kwargs = {"echo": settings.DEBUG}

if not settings.DATABASE_URL.startswith('sqlite'):
    engine_kwargs.update({"pool_pre_ping": True, "pool_size": 5, "max_overflow": 2})
else:
    engine_kwargs["connect_args"] = {"check_same_thread": False}

engine = create_engine(settings.DATABASE_URL, **engine_kwargs)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
