# uuid is the type of ids
import uuid

# FastAPI tools; Query validates URL parameters
from fastapi import APIRouter, Depends, HTTPException, Query, status

# IntegrityError is raised when a unique rule is broken
from sqlalchemy.exc import IntegrityError

# Session is the type of the database session
from sqlalchemy.orm import Session

# ownership dependency
from app.api.deps import get_owned_business

# database session dependency
from app.db.session import get_db

# models
from app.models.business import Business

# database functions
from app.repositories import delivery_zone_repo

# schemas
from app.schemas.delivery_zone import DeliveryZoneCreate, DeliveryZoneRead, DeliveryZoneUpdate

# every zone route lives under a business the user must own
router = APIRouter(prefix="/businesses/{business_id}/delivery-zones", tags=["delivery-zones"])


# create a delivery zone
@router.post("", response_model=DeliveryZoneRead, status_code=status.HTTP_201_CREATED)
def create_zone(
    data: DeliveryZoneCreate,
    business: Business = Depends(get_owned_business),
    db: Session = Depends(get_db),
):
    try:
        # save it under the verified business
        return delivery_zone_repo.create_zone(db, business.id, data.model_dump())
    except IntegrityError:
        # undo the failed save
        db.rollback()
        # this business already has a zone with that area name
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Area already exists")


# list delivery zones with paging
@router.get("", response_model=list[DeliveryZoneRead])
def list_zones(
    # how many to return (1 to 100)
    limit: int = Query(default=50, ge=1, le=100),
    # how many to skip
    offset: int = Query(default=0, ge=0),
    business: Business = Depends(get_owned_business),
    db: Session = Depends(get_db),
):
    # return one page of this business's zones
    return delivery_zone_repo.list_zones(db, business.id, limit, offset)


# get one delivery zone
@router.get("/{zone_id}", response_model=DeliveryZoneRead)
def get_zone(
    zone_id: uuid.UUID,
    business: Business = Depends(get_owned_business),
    db: Session = Depends(get_db),
):
    # look it up inside this business only
    zone = delivery_zone_repo.get_zone(db, business.id, zone_id)
    # 404 if it does not exist in this business
    if zone is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Delivery zone not found")
    # return it
    return zone


# edit a delivery zone
@router.patch("/{zone_id}", response_model=DeliveryZoneRead)
def update_zone(
    zone_id: uuid.UUID,
    data: DeliveryZoneUpdate,
    business: Business = Depends(get_owned_business),
    db: Session = Depends(get_db),
):
    # look it up inside this business only
    zone = delivery_zone_repo.get_zone(db, business.id, zone_id)
    # 404 if it does not exist in this business
    if zone is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Delivery zone not found")
    # keep only the fields the client actually sent with a real value
    changes = {k: v for k, v in data.model_dump(exclude_unset=True).items() if v is not None}
    try:
        # apply the changes
        return delivery_zone_repo.update_zone(db, zone, changes)
    except IntegrityError:
        # undo the failed save
        db.rollback()
        # renaming would collide with another zone of this business
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Area already exists")


# delete a delivery zone
@router.delete("/{zone_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_zone(
    zone_id: uuid.UUID,
    business: Business = Depends(get_owned_business),
    db: Session = Depends(get_db),
):
    # look it up inside this business only
    zone = delivery_zone_repo.get_zone(db, business.id, zone_id)
    # 404 if it does not exist in this business
    if zone is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Delivery zone not found")
    # remove it
    delivery_zone_repo.delete_zone(db, zone)