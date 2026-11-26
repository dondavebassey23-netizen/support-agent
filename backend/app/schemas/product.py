# uuid is the type of ids, datetime is the type of timestamps
import uuid
from datetime import datetime

# Decimal is the exact number type for money
from decimal import Decimal

# pydantic tools for schemas and validation
from pydantic import BaseModel, ConfigDict, Field


# data needed to create a product
class ProductCreate(BaseModel):
    # reject any field that is not listed here
    model_config = ConfigDict(extra="forbid")

    # product name
    name: str = Field(min_length=1, max_length=255)
    # optional description the bot can use
    description: str | None = Field(default=None, max_length=1000)
    # price in naira: above 0, up to 12 digits, 2 decimal places
    price: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    # whether the product is available
    in_stock: bool = True


# data allowed when editing a product (every field is optional)
class ProductUpdate(BaseModel):
    # reject any field that is not listed here
    model_config = ConfigDict(extra="forbid")

    # new name
    name: str | None = Field(default=None, min_length=1, max_length=255)
    # new description (send "" to clear it)
    description: str | None = Field(default=None, max_length=1000)
    # new price
    price: Decimal | None = Field(default=None, gt=0, max_digits=12, decimal_places=2)
    # new availability
    in_stock: bool | None = None


# the product data sent back to the client
class ProductRead(BaseModel):
    # allow building this schema straight from a database model
    model_config = ConfigDict(from_attributes=True)

    # product id
    id: uuid.UUID
    # the business that owns it
    business_id: uuid.UUID
    # product name
    name: str
    # description
    description: str | None
    # price (sent as a string like "1500.00" to avoid rounding errors)
    price: Decimal
    # availability
    in_stock: bool
    # creation time
    created_at: datetime
    # last update time
    updated_at: datetime