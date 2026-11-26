# uuid is the type of ids, datetime is the type of timestamps
import uuid
from datetime import datetime

# Decimal is the exact number type for money
from decimal import Decimal

# pydantic tools for schemas and validation
from pydantic import BaseModel, ConfigDict, Field


# data needed to create a delivery zone
class DeliveryZoneCreate(BaseModel):
    # reject unknown fields and trim spaces around text
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    # the area name
    area: str = Field(min_length=1, max_length=255)
    # the fee in naira: 0 or more, up to 12 digits, 2 decimal places
    fee: Decimal = Field(ge=0, max_digits=12, decimal_places=2)


# data allowed when editing a delivery zone (every field is optional)
class DeliveryZoneUpdate(BaseModel):
    # reject unknown fields and trim spaces around text
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    # new area name
    area: str | None = Field(default=None, min_length=1, max_length=255)
    # new fee
    fee: Decimal | None = Field(default=None, ge=0, max_digits=12, decimal_places=2)


# the delivery zone data sent back to the client
class DeliveryZoneRead(BaseModel):
    # allow building this schema straight from a database model
    model_config = ConfigDict(from_attributes=True)

    # zone id
    id: uuid.UUID
    # the business that owns it
    business_id: uuid.UUID
    # the area name
    area: str
    # the fee
    fee: Decimal
    # creation time
    created_at: datetime
    # last update time
    updated_at: datetime