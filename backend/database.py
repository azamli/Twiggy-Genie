import os

from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import DeclarativeBase, sessionmaker

# Local: SQLite. Deploy: DATABASE_URL mein Postgres ka URL do.
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./twiggy.db")

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(bind=engine, autoflush=False)


class Base(DeclarativeBase):
    pass


def add_missing_columns():
    """Keeps an existing twiggy.db working after new user fields."""
    have = {c["name"] for c in inspect(engine).get_columns("users")}
    with engine.begin() as conn:
        for column in ("name", "phone"):
            if column not in have:
                conn.execute(text(f"ALTER TABLE users ADD COLUMN {column} VARCHAR"))


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
