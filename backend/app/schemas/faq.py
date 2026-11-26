# uuid is the type of ids, datetime is the type of timestamps
import uuid
from datetime import datetime

# pydantic tools for schemas and validation
from pydantic import BaseModel, ConfigDict, Field


# data needed to create a FAQ
class FaqCreate(BaseModel):
    # reject unknown fields and trim spaces around text
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    # the question
    question: str = Field(min_length=1, max_length=500)
    # the answer
    answer: str = Field(min_length=1, max_length=2000)


# data allowed when editing a FAQ (every field is optional)
class FaqUpdate(BaseModel):
    # reject unknown fields and trim spaces around text
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    # new question
    question: str | None = Field(default=None, min_length=1, max_length=500)
    # new answer
    answer: str | None = Field(default=None, min_length=1, max_length=2000)


# the FAQ data sent back to the client
class FaqRead(BaseModel):
    # allow building this schema straight from a database model
    model_config = ConfigDict(from_attributes=True)

    # FAQ id
    id: uuid.UUID
    # the business that owns it
    business_id: uuid.UUID
    # the question
    question: str
    # the answer
    answer: str
    # creation time
    created_at: datetime
    # last update time
    updated_at: datetime