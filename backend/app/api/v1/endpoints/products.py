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
from app.repositories import product_repo

# schemas
from app.schemas.product import ProductCreate, ProductRead, ProductUpdate

# every product route lives under a business the user must own
router = APIRouter(prefix="/businesses/{business_id}/products", tags=["products"])


# create a product
@router.post("", response_model=ProductRead, status_code=status.HTTP_201_CREATED)
def create_product(
    data: ProductCreate,
    business: Business = Depends(get_owned_business),
    db: Session = Depends(get_db),
):
    # save it under the verified business
    return product_repo.create_product(db, business.id, data.model_dump())


# list products with paging
@router.get("", response_model=list[ProductRead])
def list_products(
    # how many to return (1 to 100)
    limit: int = Query(default=50, ge=1, le=100),
    # how many to skip
    offset: int = Query(default=0, ge=0),
    business: Business = Depends(get_owned_business),
    db: Session = Depends(get_db),
):
    # return one page of this business's products
    return product_repo.list_products(db, business.id, limit, offset)


# get one product
@router.get("/{product_id}", response_model=ProductRead)
def get_product(
    product_id: uuid.UUID,
    business: Business = Depends(get_owned_business),
    db: Session = Depends(get_db),
):
    # look it up inside this business only
    product = product_repo.get_product(db, business.id, product_id)
    # 404 if it does not exist in this business
    if product is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    # return it
    return product


# edit a product
@router.patch("/{product_id}", response_model=ProductRead)
def update_product(
    product_id: uuid.UUID,
    data: ProductUpdate,
    business: Business = Depends(get_owned_business),
    db: Session = Depends(get_db),
):
    # look it up inside this business only
    product = product_repo.get_product(db, business.id, product_id)
    # 404 if it does not exist in this business
    if product is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    # keep only the fields the client actually sent with a real value
    changes = {k: v for k, v in data.model_dump(exclude_unset=True).items() if v is not None}
    # apply the changes
    return product_repo.update_product(db, product, changes)


# delete a product
@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(
    product_id: uuid.UUID,
    business: Business = Depends(get_owned_business),
    db: Session = Depends(get_db),
):
    # look it up inside this business only
    product = product_repo.get_product(db, business.id, product_id)
    # 404 if it does not exist in this business
    if product is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    # remove it
    product_repo.delete_product(db, product)