# uuid is the type of ids
import uuid

# FastAPI tools
from fastapi import APIRouter, Depends, HTTPException, status

# IntegrityError is raised when a unique rule is broken
from sqlalchemy.exc import IntegrityError

# Session is the type of the database session
from sqlalchemy.orm import Session

# dependencies
from app.api.deps import get_current_user, get_owned_business

# database session dependency
from app.db.session import get_db

# models
from app.models.business import Business
from app.models.user import User

# database functions
from app.repositories import business_repo

# schemas
from app.schemas.business import BusinessCreate, BusinessRead, BusinessUpdate

# group these routes under /businesses
router = APIRouter(prefix="/businesses", tags=["businesses"])


# create a business
@router.post("", response_model=BusinessRead, status_code=status.HTTP_201_CREATED)
def create_business(
    data: BusinessCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        # save it with the logged-in user as the owner
        return business_repo.create_business(db, current_user.id, data.model_dump())
    except IntegrityError:
        # undo the failed save
        db.rollback()
        # the WhatsApp number is already used by another business
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="WhatsApp number already in use")


# list the logged-in user's businesses
@router.get("", response_model=list[BusinessRead])
def list_businesses(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    # return only this user's businesses
    return business_repo.list_businesses(db, current_user.id)


# get one business
@router.get("/{business_id}", response_model=BusinessRead)
def get_business(business: Business = Depends(get_owned_business)):
    # the dependency already checked ownership
    return business


# edit a business
@router.patch("/{business_id}", response_model=BusinessRead)
def update_business(
    data: BusinessUpdate,
    business: Business = Depends(get_owned_business),
    db: Session = Depends(get_db),
):
    # keep only the fields the client actually sent with a real value
    changes = {k: v for k, v in data.model_dump(exclude_unset=True).items() if v is not None}
    try:
        # apply the changes
        return business_repo.update_business(db, business, changes)
    except IntegrityError:
        # undo the failed save
        db.rollback()
        # the WhatsApp number is already used by another business
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="WhatsApp number already in use")


# delete a business
@router.delete("/{business_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_business(
    business: Business = Depends(get_owned_business),
    db: Session = Depends(get_db),
):
    # remove it (its products go with it)
    business_repo.delete_business(db, business)