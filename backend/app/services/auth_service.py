# Session is the type of the database session
from sqlalchemy.orm import Session

# our custom error for duplicate emails
from app.core.exceptions import EmailAlreadyRegisteredError

# password helpers
from app.core.security import hash_password, verify_password

# database functions for users
from app.repositories import user_repo

# the User model and the registration schema
from app.models.user import User
from app.schemas.user import UserCreate

# a fake hash used so login takes the same time whether or not the email exists
DUMMY_HASH = hash_password("dummy-password-used-for-timing")


# create a new account
def register_user(db: Session, data: UserCreate) -> User:
    # emails are stored in lowercase so Ada@x.com and ada@x.com are the same
    email = data.email.lower()
    # refuse if the email is already taken
    if user_repo.get_user_by_email(db, email) is not None:
        raise EmailAlreadyRegisteredError()
    # hash the password and save the user
    return user_repo.create_user(
        db,
        email=email,
        hashed_password=hash_password(data.password),
        full_name=data.full_name,
    )


# check email and password, return the user or None
def authenticate(db: Session, email: str, password: str) -> User | None:
    # look the user up by lowercase email
    user = user_repo.get_user_by_email(db, email.lower())
    # if no such user, still do a hash check so response time does not reveal that
    if user is None:
        verify_password(password, DUMMY_HASH)
        return None
    # reject wrong passwords and disabled accounts
    if not verify_password(password, user.hashed_password) or not user.is_active:
        return None
    # login is valid
    return user