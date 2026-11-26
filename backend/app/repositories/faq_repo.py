# uuid is the type of ids
import uuid

# select builds database queries
from sqlalchemy import select

# Session is the type of the database session
from sqlalchemy.orm import Session

# the FAQ table model
from app.models.faq import FAQ


# list FAQs of one business with paging
def list_faqs(db: Session, business_id: uuid.UUID, limit: int, offset: int) -> list[FAQ]:
    # query this business's FAQs, newest first, one page at a time
    stmt = (
        select(FAQ)
        .where(FAQ.business_id == business_id)
        .order_by(FAQ.created_at.desc())
        .limit(limit)
        .offset(offset)
    )
    # run it and return the results as a list
    return list(db.scalars(stmt))


# get one FAQ only if it belongs to this business
def get_faq(db: Session, business_id: uuid.UUID, faq_id: uuid.UUID) -> FAQ | None:
    # filter by BOTH ids so a FAQ cannot be reached through another business
    stmt = select(FAQ).where(FAQ.id == faq_id, FAQ.business_id == business_id)
    # return the match or None
    return db.scalar(stmt)


# create a FAQ for a business
def create_faq(db: Session, business_id: uuid.UUID, data: dict) -> FAQ:
    # build the object; business_id comes from the checked URL, never from the body
    faq = FAQ(business_id=business_id, **data)
    # stage it for saving
    db.add(faq)
    # write it to the database
    db.commit()
    # reload it so generated values are filled in
    db.refresh(faq)
    # return the saved FAQ
    return faq


# update fields on a FAQ
def update_faq(db: Session, faq: FAQ, changes: dict) -> FAQ:
    # set each changed field on the object
    for field, value in changes.items():
        setattr(faq, field, value)
    # write the changes
    db.commit()
    # reload it so updated_at is fresh
    db.refresh(faq)
    # return the updated FAQ
    return faq


# delete a FAQ
def delete_faq(db: Session, faq: FAQ) -> None:
    # stage the deletion
    db.delete(faq)
    # write it to the database
    db.commit()