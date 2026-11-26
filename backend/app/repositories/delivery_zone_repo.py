# uuid is the type of ids
import uuid

# select builds database queries
from sqlalchemy import select

# Session is the type of the database session
from sqlalchemy.orm import Session

# the DeliveryZone table model
from app.models.delivery_zone import DeliveryZone


# list delivery zones of one business with paging
def list_zones(db: Session, business_id: uuid.UUID, limit: int, offset: int) -> list[DeliveryZone]:
    # query this business's zones in alphabetical order, one page at a time
    stmt = (
        select(DeliveryZone)
        .where(DeliveryZone.business_id == business_id)
        .order_by(DeliveryZone.area)
        .limit(limit)
        .offset(offset)
    )
    # run it and return the results as a list
    return list(db.scalars(stmt))


# get one zone only if it belongs to this business
def get_zone(db: Session, business_id: uuid.UUID, zone_id: uuid.UUID) -> DeliveryZone | None:
    # filter by BOTH ids so a zone cannot be reached through another business
    stmt = select(DeliveryZone).where(
        DeliveryZone.id == zone_id, DeliveryZone.business_id == business_id
    )
    # return the match or None
    return db.scalar(stmt)


# create a zone for a business
def create_zone(db: Session, business_id: uuid.UUID, data: dict) -> DeliveryZone:
    # build the object; business_id comes from the checked URL, never from the body
    zone = DeliveryZone(business_id=business_id, **data)
    # stage it for saving
    db.add(zone)
    # write it to the database
    db.commit()
    # reload it so generated values are filled in
    db.refresh(zone)
    # return the saved zone
    return zone


# update fields on a zone
def update_zone(db: Session, zone: DeliveryZone, changes: dict) -> DeliveryZone:
    # set each changed field on the object
    for field, value in changes.items():
        setattr(zone, field, value)
    # write the changes
    db.commit()
    # reload it so updated_at is fresh
    db.refresh(zone)
    # return the updated zone
    return zone


# delete a zone
def delete_zone(db: Session, zone: DeliveryZone) -> None:
    # stage the deletion
    db.delete(zone)
    # write it to the database
    db.commit()