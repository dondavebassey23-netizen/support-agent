# Generator type hint for the get_db function
from collections.abc import Generator

# create_engine opens the connection to Postgres
from sqlalchemy import create_engine

# Session is the type of a database session, sessionmaker builds sessions
from sqlalchemy.orm import Session, sessionmaker

# import our settings
from app.core.config import settings

# the engine manages the pool of database connections
# pool_pre_ping checks a connection is alive before using it
engine = create_engine(settings.database_url, pool_pre_ping=True)

# factory that creates a new session for each request
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


# FastAPI dependency that gives each request its own session
def get_db() -> Generator[Session, None, None]:
    # open a new session
    db = SessionLocal()
    try:
        # hand the session to the route
        yield db
    finally:
        # always close the session when the request ends
        db.close()