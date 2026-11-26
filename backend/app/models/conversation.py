# uuid creates random ids
import uuid

# datetime is the type of timestamps
from datetime import datetime

# column types and constraints
from sqlalchemy import DateTime, ForeignKey, String, UniqueConstraint, func

# Mapped and mapped_column define typed columns
from sqlalchemy.orm import Mapped, mapped_column

# import the shared Base and the timestamp columns
from app.db.base import Base, TimestampMixin


# the conversations table: one row per customer per business
class Conversation(TimestampMixin, Base):
    # the real table name in Postgres
    __tablename__ = "conversations"
    # one customer has only one conversation with a business
    __table_args__ = (
        UniqueConstraint("business_id", "customer_phone", name="uq_conversation_business_customer"),
    )

    # random UUID primary key
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    # the business this conversation belongs to; deleting the business deletes it
    business_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("businesses.id", ondelete="CASCADE"), index=True
    )
    # the customer's phone number in +countrycode format
    customer_phone: Mapped[str] = mapped_column(String(20))
    # the name from the customer's WhatsApp profile (may be empty)
    customer_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    # "bot" means the bot replies, "human" means the owner took over
    status: Mapped[str] = mapped_column(String(10), default="bot")
    # time of the latest message, used to sort chats in the dashboard
    last_message_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )