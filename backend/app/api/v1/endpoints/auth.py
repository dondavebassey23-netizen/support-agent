# FastAPI tools: Depends injects, HTTPException returns errors, Request and Response are needed for cookies and rate limits, status has HTTP codes
from fastapi import APIRouter, Depends, HTTPException, Request, Response, status

# Session is the type of the database session
from sqlalchemy.orm import Session

# current user dependency
from app.api.deps import get_current_user

# settings, errors, rate limiter, security helpers
from app.core.config import settings
from app.core.exceptions import EmailAlreadyRegisteredError
from app.core.rate_limit import limiter
from app.core.security import COOKIE_NAME, create_access_token

# database session dependency
from app.db.session import get_db

# the User model
from app.models.user import User

# request and response schemas
from app.schemas.auth import LoginRequest
from app.schemas.user import UserCreate, UserRead

# business logic
from app.services import auth_service

# group these routes under /auth
router = APIRouter(prefix="/auth", tags=["auth"])


# create a new account
@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
# allow 5 registrations per minute per IP
@limiter.limit("5/minute")
def register(request: Request, data: UserCreate, db: Session = Depends(get_db)):
    try:
        # create the user
        return auth_service.register_user(db, data)
    except EmailAlreadyRegisteredError:
        # return 409 Conflict if the email is taken
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")


# log in and set the login cookie
@router.post("/login", response_model=UserRead)
# allow 5 login attempts per minute per IP to slow down password guessing
@limiter.limit("5/minute")
def login(
    request: Request,
    response: Response,
    data: LoginRequest,
    db: Session = Depends(get_db),
):
    # check the email and password
    user = auth_service.authenticate(db, data.email, data.password)
    # same vague message for wrong email or wrong password
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password"
        )
    # create the login token
    token = create_access_token(str(user.id))
    # store it in a cookie that JavaScript cannot read
    response.set_cookie(
        key=COOKIE_NAME,
        value=token,
        httponly=True,
        secure=settings.cookie_secure,
        samesite="lax",
        max_age=settings.access_token_expire_minutes * 60,
        path="/",
    )
    # return the user data
    return user


# log out by deleting the cookie
@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(response: Response):
    # remove the login cookie
    response.delete_cookie(key=COOKIE_NAME, path="/")


# return the currently logged-in user
@router.get("/me", response_model=UserRead)
def me(current_user: User = Depends(get_current_user)):
    # the dependency already did the checking
    return current_user