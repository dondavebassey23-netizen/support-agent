# uuid creates random ids
import uuid

# ForeignKey links tables, String sets a text column type
from sqlalchemy import ForeignKey, String

# Mapped and mapped_column define typed columns
from sqlalchemy.orm import Mapped, mapped_column

# import the shared Base and the timestamp columns
from app.db.base import Base, TimestampMixin


# the businesses table: one row per seller using the bot
class Business(TimestampMixin, Base):
    # the real table name in Postgres
    __tablename__ = "businesses"

    # random UUID primary key
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    # the user who owns this business; deleting the user deletes the business
    owner_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    # the business name shown to customers
    name: Mapped[str] = mapped_column(String(255))
    # the WhatsApp number customers message (unique, filled in later during setup)
    whatsapp_number: Mapped[str | None] = mapped_column(
        String(20), unique=True, nullable=True
    )
    # the owner's phone number for order alerts
    owner_phone: Mapped[str] = mapped_column(String(20))
    # default reply language: en, pcm (Pidgin), yo, ha, ig
    default_language: Mapped[str] = mapped_column(String(10), default="en")
    # master switch to turn the bot on or off for this business
    bot_enabled: Mapped[bool] = mapped_column(default=True)
    # Meta's id for the business phone number, used to find the business when a message arrives
    whatsapp_phone_number_id: Mapped[str | None] = mapped_column(
        String(64), unique=True, nullable=True
    )