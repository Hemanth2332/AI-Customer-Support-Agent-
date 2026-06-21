from pathlib import Path

from app.database.seed import ensure_demo_approval_case, seed_if_empty
from app.database.session import Base, engine


def ensure_directories() -> None:
    Path("app/data").mkdir(parents=True, exist_ok=True)


def init_db() -> None:
    ensure_directories()
    Base.metadata.create_all(bind=engine)


def init_db_with_seed() -> bool:
    init_db()
    seeded = seed_if_empty()
    ensure_demo_approval_case()
    return seeded
