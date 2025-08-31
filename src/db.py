# src/db.py
from __future__ import annotations
from sqlalchemy import create_engine, text
from sqlalchemy.orm import scoped_session, sessionmaker
from .models import Base

_engine = None
_Session = None


def set_engine(database_url: str):
    """Initialize the database engine and session factory."""
    global _engine, _Session
    connect_args = {}
    if database_url.startswith("sqlite"):
        # SQLite needs this flag for multithreaded apps like Gunicorn
        connect_args = {"check_same_thread": False}

    _engine = create_engine(
        database_url,
        echo=False,
        future=True,
        pool_pre_ping=True,
        connect_args=connect_args,
    )
    _Session = scoped_session(
        sessionmaker(bind=_engine, autoflush=False, autocommit=False, future=True)
    )


def create_tables():
    """Create database tables based on models."""
    Base.metadata.create_all(bind=_engine)


def get_session():
    """Return a session object."""
    return _Session()


def remove_session():
    """Clean up session after each request."""
    if _Session is not None:
        _Session.remove()


def health_check():
    """Verify DB connectivity for readiness probe."""
    try:
        with _engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return True, "db ok"
    except Exception as e:
        return False, str(e)
