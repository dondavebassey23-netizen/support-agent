# APIRouter groups routes, Depends injects dependencies
from fastapi import APIRouter, Depends

# text lets us run a raw SQL string safely
from sqlalchemy import text

# Session is the type of the database session
from sqlalchemy.orm import Session

# database session dependency
from app.db.session import get_db

# create the router
router = APIRouter(tags=["health"])


# basic health check
@router.get("/")
def health():
    # confirm the server is running
    return {"status": "ok"}


# database health check
@router.get("/health/db")
def health_db(db: Session = Depends(get_db)):
    # run the simplest possible query to test the connection
    db.execute(text("SELECT 1"))
    # no error means the database is reachable
    return {"database": "ok"}