# uuid creates random ids
import uuid

# ForeignKey links tables, String sets a text column type
from sqlalchemy import ForeignKey, String

# Mapped and mapped_column define typed columns
from sqlalchemy.orm import Mapped, mapped_column

# import the shared Base and the timestamp columns
from app.db.base import Base, TimestampMixin


# the faqs table: questions and answers the bot can use
class FAQ(TimestampMixin, Base):
    # the real table name in Postgres
    __tablename__ = "faqs"

    # random UUID primary key
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    # the business that owns this FAQ; deleting the business deletes its FAQs
    business_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("businesses.id", ondelete="CASCADE"), index=True
    )
    # the question customers ask
    question: Mapped[str] = mapped_column(String(500))
    # the answer the bot should give
    answer: Mapped[str] = mapped_column(String(2000))