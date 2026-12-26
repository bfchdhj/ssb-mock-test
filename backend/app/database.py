from sqlalchemy import create_engine, event, inspect, text
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from .config import DATABASE_URL

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args)

if DATABASE_URL.startswith("sqlite"):

    @event.listens_for(engine, "connect")
    def _sqlite_pragmas(dbapi_conn, _):
        cur = dbapi_conn.cursor()
        cur.execute("PRAGMA foreign_keys=ON")
        cur.execute("PRAGMA journal_mode=WAL")
        cur.close()


SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


def upgrade_database() -> None:
    """Bring a database made by an older version up to date without losing data."""
    from .config import EXAMS, RENAMED_EXAMS

    added = {
        "papers": {"kind": "VARCHAR(20) NOT NULL DEFAULT 'paper'", "owner_key": "VARCHAR(80)", "day": "VARCHAR(10)"},
        "questions": {"explanation": "TEXT NOT NULL DEFAULT ''", "difficulty": "VARCHAR(1) NOT NULL DEFAULT ''",
                      "concept": "VARCHAR(300)", "explained_by": "VARCHAR(10) NOT NULL DEFAULT ''"},
        "attempts": {"question_times": "JSON"},
    }
    tables = inspect(engine).get_table_names()
    for table, columns in added.items():
        if table not in tables:
            continue
        have = {c["name"] for c in inspect(engine).get_columns(table)}
        with engine.begin() as conn:
            for name, kind in columns.items():
                if name not in have:
                    conn.execute(text(f"ALTER TABLE {table} ADD COLUMN {name} {kind}"))

    if "exam" not in {c["name"] for c in inspect(engine).get_columns("papers")}:
        default = EXAMS[0].replace("'", "''")
        with engine.begin() as conn:
            conn.execute(text(f"ALTER TABLE papers ADD COLUMN exam VARCHAR(60) NOT NULL DEFAULT '{default}'"))
    with engine.begin() as conn:
        for old, new in RENAMED_EXAMS.items():
            conn.execute(text("UPDATE papers SET exam = :new WHERE exam = :old"), {"new": new, "old": old})


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
