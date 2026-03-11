import logging

from sqlalchemy import create_engine, text
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import declarative_base, sessionmaker
from app.config import settings

logger = logging.getLogger(__name__)

PLACEHOLDER_DATABASE_URLS = {
    "postgresql://postgres:password@localhost:5432/chatmate_db",
    "postgresql://postgres:1234@localhost:5432/chatmate_db",
}


def _engine_kwargs(database_url: str) -> dict:
    kwargs = {
        "pool_pre_ping": True,
        "pool_recycle": settings.DATABASE_POOL_RECYCLE_SECONDS,
    }
    if database_url.startswith("sqlite"):
        kwargs["connect_args"] = {"check_same_thread": False}
    else:
        kwargs["pool_size"] = settings.DATABASE_POOL_SIZE
        kwargs["max_overflow"] = settings.DATABASE_MAX_OVERFLOW
    return kwargs


def _create_engine(database_url: str):
    return create_engine(database_url, **_engine_kwargs(database_url))


def _can_connect(database_url: str) -> bool:
    probe_engine = _create_engine(database_url)
    try:
        with probe_engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return True
    finally:
        probe_engine.dispose()


def _resolve_database_url() -> str:
    database_url = settings.DATABASE_URL
    if database_url not in PLACEHOLDER_DATABASE_URLS:
        return database_url

    try:
        if _can_connect(database_url):
            return database_url
    except OperationalError as exc:
        logger.warning(
            "Local Postgres credentials failed for the placeholder DATABASE_URL. "
            "Falling back to SQLite at %s. Error: %s",
            settings.SQLITE_FALLBACK_URL,
            exc,
        )

    return settings.SQLITE_FALLBACK_URL


active_database_url = _resolve_database_url()
engine = _create_engine(active_database_url)
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,
    bind=engine,
)
Base = declarative_base()


def database_backend() -> str:
    return "sqlite" if active_database_url.startswith("sqlite") else "postgresql"


def database_health() -> bool:
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return True
    except OperationalError:
        return False


def init_database():
    from app import models  # noqa: F401

    Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
