# uuid creates random ids
import uuid

# Decimal is the exact number type for money
from decimal import Decimal

# ForeignKey links tables, Numeric and String set column types
from sqlalchemy import ForeignKey, Numeric, String

# Mapped and mapped_column define typed columns
from sqlalchemy.orm import Mapped, mapped_column

# import the shared Base and the timestamp columns
from app.db.base import Base, TimestampMixin


# the products table: items a business sells
class Product(TimestampMixin, Base):
    # the real table name in Postgres
    __tablename__ = "products"

    # random UUID primary key
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    # the business that owns this product; deleting the business deletes its products
    business_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("businesses.id", ondelete="CASCADE"), index=True
    )
    # product name
    name: Mapped[str] = mapped_column(String(255))
    # optional description the bot can use when answering questions
    description: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    # price in naira, stored as an exact decimal (never use float for money)
    price: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    # whether the product is available right now
    in_stock: Mapped[bool] = mapped_column(default=True)