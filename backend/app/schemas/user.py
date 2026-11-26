# uuid is the type of the user id
import uuid

# BaseModel is the base for schemas, ConfigDict and EmailStr add options and email checking, Field adds rules
from pydantic import BaseModel, ConfigDict, EmailStr, Field


# the data required to register
class UserCreate(BaseModel):
    # a valid email address
    email: EmailStr
    # password between 8 and 128 characters
    password: str = Field(min_length=8, max_length=128)
    # the person's full name
    full_name: str = Field(min_length=1, max_length=255)


# the user data we send back (never includes the password)
class UserRead(BaseModel):
    # allow building this schema straight from a database model
    model_config = ConfigDict(from_attributes=True)

    # the user id
    id: uuid.UUID
    # the user email
    email: EmailStr
    # the user full name
    full_name: str
    # whether the account is active
    is_active: bool