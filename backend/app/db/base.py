# datetime is the Python type for timestamps
from datetime import datetime

# DateTime sets the column type, func gives access to SQL functions like now()
from sqlalchemy import DateTime, func

# DeclarativeBase is the parent of all models, Mapped and mapped_column define columns
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


# every model inherits from this Base class
class Base(DeclarativeBase):
    # nothing extra needed here
    pass


# reusable columns that every table gets
class TimestampMixin:
    # time the row was created, set by the database
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    # time the row was last changed, refreshed automatically on every update
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )