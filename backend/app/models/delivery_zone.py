# uuid creates random ids
import uuid

# Decimal is the exact number type for money
from decimal import Decimal

# ForeignKey links tables, Numeric and String set column types, UniqueConstraint blocks duplicates
from sqlalchemy import ForeignKey, Numeric, String, UniqueConstraint

# Mapped and mapped_column define typed columns
from sqlalchemy.orm import Mapped, mapped_column

# import the shared Base and the timestamp columns
from app.db.base import Base, TimestampMixin


# the delivery_zones table: areas a business delivers to and the fee for each
class DeliveryZone(TimestampMixin, Base):
    # the real table name in Postgres
    __tablename__ = "delivery_zones"
    # one business cannot have the same area twice
    __table_args__ = (UniqueConstraint("business_id", "area", name="uq_zone_business_area"),)

    # random UUID primary key
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    # the business that owns this zone; deleting the business deletes its zones
    business_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("businesses.id", ondelete="CASCADE"), index=True
    )
    # the area name, for example "Ikeja" or "Lekki"
    area: Mapped[str] = mapped_column(String(255))
    # the delivery fee in naira (0 means free delivery)
    fee: Mapped[Decimal] = mapped_column(Numeric(12, 2))