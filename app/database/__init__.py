from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, declarative_base, sessionmaker


class Base(DeclarativeBase):
    pass


engine = create_engine("sqlite+pysqlite:///:memory:", echo=True)


SessionLocal = sessionmaker(
    autocommit=False, autoflush=False, bind=engine
)


def get_db():
    db = SessionLocal()
    try:
        yield db

    finally:
        db.close()
