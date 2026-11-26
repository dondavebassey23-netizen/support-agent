# uuid is the type of ids
import uuid

# select builds database queries
from sqlalchemy import select

# Session is the type of the database session
from sqlalchemy.orm import Session

# the Business table model
from app.models.business import Business


# list all businesses that belong to one owner
def list_businesses(db: Session, owner_id: uuid.UUID) -> list[Business]:
    # query only this owner's rows, newest first
    stmt = select(Business).where(Business.owner_id == owner_id).order_by(Business.created_at.desc())
    # run it and return the results as a list
    return list(db.scalars(stmt))


# get one business only if it belongs to this owner
def get_business(db: Session, owner_id: uuid.UUID, business_id: uuid.UUID) -> Business | None:
    # filter by BOTH the id and the owner so nobody can reach another owner's data
    stmt = select(Business).where(Business.id == business_id, Business.owner_id == owner_id)
    # return the match or None
    return db.scalar(stmt)


# create a business for an owner
def create_business(db: Session, owner_id: uuid.UUID, data: dict) -> Business:
    # build the object; owner_id comes from the logged-in user, never from the request
    business = Business(owner_id=owner_id, **data)
    # stage it for saving
    db.add(business)
    # write it to the database
    db.commit()
    # reload it so generated values are filled in
    db.refresh(business)
    # return the saved business
    return business


# update fields on a business
def update_business(db: Session, business: Business, changes: dict) -> Business:
    # set each changed field on the object
    for field, value in changes.items():
        setattr(business, field, value)
    # write the changes
    db.commit()
    # reload it so updated_at is fresh
    db.refresh(business)
    # return the updated business
    return business


# delete a business (its products are removed by the database cascade)
def delete_business(db: Session, business: Business) -> None:
    # stage the deletion
    db.delete(business)
    # write it to the database
    db.commit()

# find the business that owns a WhatsApp phone number id (used when a message arrives)
def get_business_by_phone_number_id(db: Session, phone_number_id: str) -> Business | None:
    # build and run the query, returning the match or None
    return db.scalar(select(Business).where(Business.whatsapp_phone_number_id == phone_number_id))