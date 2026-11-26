# uuid is the type of ids, datetime is the type of timestamps
import uuid
from datetime import datetime

# Literal limits a value to a fixed set of choices
from typing import Literal

# pydantic tools for schemas and validation
from pydantic import BaseModel, ConfigDict, Field, field_validator

# phone cleaning helper
from app.utils.phone import normalize_phone

# the languages the bot can reply in: English, Pidgin, Yoruba, Hausa, Igbo
Language = Literal["en", "pcm", "yo", "ha", "ig"]


# data needed to create a business
class BusinessCreate(BaseModel):
    # reject any field that is not listed here (blocks mass-assignment attacks)
    model_config = ConfigDict(extra="forbid")

    # business name
    name: str = Field(min_length=1, max_length=255)
    # owner phone for order alerts
    owner_phone: str
    # the WhatsApp number customers message (can be added later)
    whatsapp_number: str | None = None
    # Meta's id for the business phone number (digits only)
    whatsapp_phone_number_id: str | None = Field(default=None, max_length=64, pattern=r"^\d+$")
    # default reply language
    default_language: Language = "en"

    # clean both phone fields into +234 format
    @field_validator("owner_phone", "whatsapp_number")
    @classmethod
    def clean_phone(cls, value: str | None) -> str | None:
        # leave empty values alone
        if value is None:
            return value
        # normalise the number
        return normalize_phone(value)


# data allowed when editing a business (every field is optional)
class BusinessUpdate(BaseModel):
    # reject any field that is not listed here
    model_config = ConfigDict(extra="forbid")

    # new business name
    name: str | None = Field(default=None, min_length=1, max_length=255)
    # new owner phone
    owner_phone: str | None = None
    # new WhatsApp number
    whatsapp_number: str | None = None
    # Meta's id for the business phone number (digits only)
    whatsapp_phone_number_id: str | None = Field(default=None, max_length=64, pattern=r"^\d+$")
    # new default language
    default_language: Language | None = None
    # turn the bot on or off
    bot_enabled: bool | None = None

    # clean both phone fields into +234 format
    @field_validator("owner_phone", "whatsapp_number")
    @classmethod
    def clean_phone(cls, value: str | None) -> str | None:
        # leave empty values alone
        if value is None:
            return value
        # normalise the number
        return normalize_phone(value)


# the business data sent back to the client
class BusinessRead(BaseModel):
    # allow building this schema straight from a database model
    model_config = ConfigDict(from_attributes=True)

    # business id
    id: uuid.UUID
    # business name
    name: str
    # owner phone
    owner_phone: str
    # WhatsApp number
    whatsapp_number: str | None
        # Meta's id for the business phone number
    whatsapp_phone_number_id: str | None
    # default language
    default_language: str
    # whether the bot is on
    bot_enabled: bool
    # creation time
    created_at: datetime
    # last update time
    updated_at: datetime