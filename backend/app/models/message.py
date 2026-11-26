# uuid creates random ids
import uuid

# column types
from sqlalchemy import ForeignKey, String, Text

# Mapped and mapped_column define typed columns
from sqlalchemy.orm import Mapped, mapped_column

# import the shared Base and the timestamp columns
from app.db.base import Base, TimestampMixin


# the messages table: every message in a conversation
class Message(TimestampMixin, Base):
    # the real table name in Postgres
    __tablename__ = "messages"

    # random UUID primary key
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    # the conversation this message belongs to; deleting the conversation deletes it
    conversation_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("conversations.id", ondelete="CASCADE"), index=True
    )
    # who sent it: "customer", "bot" or "owner"
    role: Mapped[str] = mapped_column(String(10))
    # the message text
    body: Mapped[str] = mapped_column(Text)
    # WhatsApp's message id; unique so a message delivered twice is saved once
    wa_message_id: Mapped[str | None] = mapped_column(String(255), unique=True, nullable=True)