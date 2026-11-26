# uuid creates random ids that cannot be guessed
import uuid

# String sets a text column type
from sqlalchemy import String

# Mapped and mapped_column define typed columns
from sqlalchemy.orm import Mapped, mapped_column

# import the shared Base and the timestamp columns
from app.db.base import Base, TimestampMixin


# the users table: people who log in to the dashboard
class User(TimestampMixin, Base):
    # the real table name in Postgres
    __tablename__ = "users"

    # random UUID primary key (safer than 1, 2, 3 because it cannot be guessed)
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    # login email, must be unique, indexed for fast lookup
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    # the Argon2 hash of the password (never the plain password)
    hashed_password: Mapped[str] = mapped_column(String(255))
    # the person's full name
    full_name: Mapped[str] = mapped_column(String(255))
    # lets you disable an account without deleting it
    is_active: Mapped[bool] = mapped_column(default=True)