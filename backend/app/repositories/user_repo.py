# uuid is the type of the user id
import uuid

# select builds database queries
from sqlalchemy import select

# Session is the type of the database session
from sqlalchemy.orm import Session

# import the User table model
from app.models.user import User


# find a user by email, or None if not found
def get_user_by_email(db: Session, email: str) -> User | None:
    # build and run the query, returning the first match
    return db.scalar(select(User).where(User.email == email))


# find a user by id, or None if not found
def get_user_by_id(db: Session, user_id: uuid.UUID) -> User | None:
    # build and run the query, returning the first match
    return db.scalar(select(User).where(User.id == user_id))


# save a new user to the database
def create_user(db: Session, email: str, hashed_password: str, full_name: str) -> User:
    # build the user object
    user = User(email=email, hashed_password=hashed_password, full_name=full_name)
    # stage it for saving
    db.add(user)
    # write it to the database
    db.commit()
    # reload it so database-generated values like timestamps are filled in
    db.refresh(user)
    # return the saved user
    return user