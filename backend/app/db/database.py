from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from app.core.config import settings


def _resolve_sync_db_url() -> str:
    db_url = getattr(settings, "DATABASE_URL_SYNC", "") or settings.DATABASE_URL
    if "sqlite+aiosqlite" in db_url:
        db_url = db_url.replace("sqlite+aiosqlite", "sqlite")
    if "postgresql+asyncpg" in db_url:
        db_url = db_url.replace("postgresql+asyncpg", "postgresql+psycopg2")
    return db_url


db_url = _resolve_sync_db_url()
is_sqlite = db_url.startswith("sqlite")

engine_kwargs = {
    "pool_pre_ping": True,
}
if is_sqlite:
    engine_kwargs["connect_args"] = {"check_same_thread": False}
else:
    engine_kwargs["pool_size"] = settings.DB_POOL_SIZE
    engine_kwargs["max_overflow"] = settings.DB_MAX_OVERFLOW

engine = create_engine(db_url, **engine_kwargs)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    from sqlalchemy import inspect, text
    from app.db import models  # noqa: F401
    Base.metadata.create_all(bind=engine)

    # Non-destructive column sync for existing local SQLite databases
    if is_sqlite:
        inspector = inspect(engine)
        existing_tables = set(inspector.get_table_names())
        migrations = [
            ("questions", "language", "VARCHAR(50) DEFAULT 'General'"),
            ("challenges", "analysis_id", "INTEGER"),
            ("challenges", "language", "VARCHAR(50) DEFAULT 'Python'"),
            ("challenges", "expected_io", "TEXT"),
            ("challenges", "constraints", "TEXT"),
            ("challenges", "test_cases", "JSON"),
            ("collab_sessions", "code_content", "TEXT DEFAULT ''"),
        ]
        with engine.begin() as conn:
            for table, col, ddl in migrations:
                if table in existing_tables:
                    cols = {c["name"] for c in inspector.get_columns(table)}
                    if col not in cols:
                        conn.execute(text(f"ALTER TABLE {table} ADD COLUMN {col} {ddl}"))

            # Fix legacy SQLite audit_log tables where id was BIGINT (non-autoincrement in SQLite)
            if "audit_log" in existing_tables:
                audit_cols = {c["name"]: str(c["type"]).upper() for c in inspector.get_columns("audit_log")}
                if "BIGINT" in audit_cols.get("id", ""):
                    conn.execute(text(
                        "CREATE TABLE audit_log_new ("
                        "id INTEGER PRIMARY KEY AUTOINCREMENT, "
                        "user_id INTEGER REFERENCES users(id) ON DELETE SET NULL, "
                        "action VARCHAR(100) NOT NULL, "
                        "resource_type VARCHAR(50), "
                        "resource_id INTEGER, "
                        "details JSON, "
                        "result VARCHAR(50), "
                        "ip_address VARCHAR(45), "
                        "timestamp DATETIME DEFAULT CURRENT_TIMESTAMP)"
                    ))
                    conn.execute(text(
                        "INSERT INTO audit_log_new (id, user_id, action, resource_type, resource_id, details, result, ip_address, timestamp) "
                        "SELECT id, user_id, action, resource_type, resource_id, details, result, ip_address, timestamp FROM audit_log"
                    ))
                    conn.execute(text("DROP TABLE audit_log"))
                    conn.execute(text("ALTER TABLE audit_log_new RENAME TO audit_log"))
                    conn.execute(text("CREATE INDEX IF NOT EXISTS ix_audit_user_action ON audit_log (user_id, action)"))
                    conn.execute(text("CREATE INDEX IF NOT EXISTS ix_audit_timestamp ON audit_log (timestamp)"))
