# BaseModel is the base for schemas, EmailStr checks emails, Field adds rules
from pydantic import BaseModel, EmailStr, Field


# the data required to log in
class LoginRequest(BaseModel):
    # the account email
    email: EmailStr
    # the account password
    password: str = Field(min_length=1, max_length=128)