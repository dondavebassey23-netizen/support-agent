# uuid is the type of ids
import uuid

# FastAPI tools; Query validates URL parameters
from fastapi import APIRouter, Depends, HTTPException, Query, status

# Session is the type of the database session
from sqlalchemy.orm import Session

# ownership dependency
from app.api.deps import get_owned_business

# database session dependency
from app.db.session import get_db

# models
from app.models.business import Business

# database functions
from app.repositories import faq_repo

# schemas
from app.schemas.faq import FaqCreate, FaqRead, FaqUpdate

# every FAQ route lives under a business the user must own
router = APIRouter(prefix="/businesses/{business_id}/faqs", tags=["faqs"])


# create a FAQ
@router.post("", response_model=FaqRead, status_code=status.HTTP_201_CREATED)
def create_faq(
    data: FaqCreate,
    business: Business = Depends(get_owned_business),
    db: Session = Depends(get_db),
):
    # save it under the verified business
    return faq_repo.create_faq(db, business.id, data.model_dump())


# list FAQs with paging
@router.get("", response_model=list[FaqRead])
def list_faqs(
    # how many to return (1 to 100)
    limit: int = Query(default=50, ge=1, le=100),
    # how many to skip
    offset: int = Query(default=0, ge=0),
    business: Business = Depends(get_owned_business),
    db: Session = Depends(get_db),
):
    # return one page of this business's FAQs
    return faq_repo.list_faqs(db, business.id, limit, offset)


# get one FAQ
@router.get("/{faq_id}", response_model=FaqRead)
def get_faq(
    faq_id: uuid.UUID,
    business: Business = Depends(get_owned_business),
    db: Session = Depends(get_db),
):
    # look it up inside this business only
    faq = faq_repo.get_faq(db, business.id, faq_id)
    # 404 if it does not exist in this business
    if faq is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="FAQ not found")
    # return it
    return faq


# edit a FAQ
@router.patch("/{faq_id}", response_model=FaqRead)
def update_faq(
    faq_id: uuid.UUID,
    data: FaqUpdate,
    business: Business = Depends(get_owned_business),
    db: Session = Depends(get_db),
):
    # look it up inside this business only
    faq = faq_repo.get_faq(db, business.id, faq_id)
    # 404 if it does not exist in this business
    if faq is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="FAQ not found")
    # keep only the fields the client actually sent with a real value
    changes = {k: v for k, v in data.model_dump(exclude_unset=True).items() if v is not None}
    # apply the changes
    return faq_repo.update_faq(db, faq, changes)


# delete a FAQ
@router.delete("/{faq_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_faq(
    faq_id: uuid.UUID,
    business: Business = Depends(get_owned_business),
    db: Session = Depends(get_db),
):
    # look it up inside this business only
    faq = faq_repo.get_faq(db, business.id, faq_id)
    # 404 if it does not exist in this business
    if faq is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="FAQ not found")
    # remove it
    faq_repo.delete_faq(db, faq)