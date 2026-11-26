# datetime tools used to set the token expiry time
from datetime import datetime, timedelta, timezone

# PyJWT creates and verifies login tokens
import jwt

# PasswordHash hashes passwords with Argon2
from pwdlib import PasswordHash

# import our settings
from app.core.config import settings

# name of the cookie that holds the login token
COOKIE_NAME = "access_token"

# hasher using the recommended Argon2 settings
password_hasher = PasswordHash.recommended()


# turn a plain password into a safe hash
def hash_password(password: str) -> str:
    # return the Argon2 hash string
    return password_hasher.hash(password)


# check a plain password against a stored hash
def verify_password(plain_password: str, hashed_password: str) -> bool:
    # return True only if they match
    return password_hasher.verify(plain_password, hashed_password)


# create a signed login token for a user id
def create_access_token(user_id: str) -> str:
    # work out when the token expires
    expire = datetime.now(timezone.utc) + timedelta(
        minutes=settings.access_token_expire_minutes
    )
    # the data stored inside the token: who it is for and when it expires
    payload = {"sub": user_id, "exp": expire}
    # sign the token with our secret key
    return jwt.encode(payload, settings.secret_key, algorithm=settings.jwt_algorithm)


# read a token and return the user id inside it, or None if it is invalid or expired
def decode_access_token(token: str) -> str | None:
    try:
        # verify the signature and expiry, allowing only our algorithm
        payload = jwt.decode(
            token, settings.secret_key, algorithms=[settings.jwt_algorithm]
        )
    except jwt.PyJWTError:
        # bad signature, expired, or malformed token
        return None
    # return the user id stored in the token
    return payload.get("sub")