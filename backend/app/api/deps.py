# Cookie reads cookies, Depends injects dependencies, HTTPException returns errors, status has HTTP codes
from fastapi import Cookie, Depends, HTTPException, status

# Session is the type of the database session
from sqlalchemy.orm import Session

# token helper and the cookie name
from app.core.security import COOKIE_NAME, decode_access_token

# database session dependency
from app.db.session import get_db

# the User model
from app.models.user import User

# user database functions
from app.repositories import user_repo

# uuid converts the token's text id back into a UUID
import uuid

# the Business model and its repository
from app.models.business import Business
from app.repositories import business_repo


# dependency that returns the logged-in user or rejects the request
def get_current_user(
    # read the login token from the cookie
    access_token: str | None = Cookie(default=None, alias=COOKIE_NAME),
    # get a database session
    db: Session = Depends(get_db),
) -> User:
    # the error returned for any authentication problem
    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated"
    )
    # no cookie means not logged in
    if access_token is None:
        raise unauthorized
    # read the user id from the token
    user_id = decode_access_token(access_token)
    # invalid or expired token
    if user_id is None:
        raise unauthorized
    try:
        # convert the text id into a UUID
        parsed_id = uuid.UUID(user_id)
    except ValueError:
        # the id inside the token was not a valid UUID
        raise unauthorized
    # load the user from the database
    user = user_repo.get_user_by_id(db, parsed_id)
    # user deleted or disabled
    if user is None or not user.is_active:
        raise unauthorized
    # return the authenticated user
    return user

# dependency that returns the business from the URL, only if the logged-in user owns it
def get_owned_business(
    # the business id taken from the URL path
    business_id: uuid.UUID,
    # the logged-in user
    current_user: User = Depends(get_current_user),
    # a database session
    db: Session = Depends(get_db),
) -> Business:
    # look it up using BOTH the id and the owner
    business = business_repo.get_business(db, current_user.id, business_id)
    # 404 (not 403) so we never reveal that someone else's business exists
    if business is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Business not found")
    # return the verified business
    return business