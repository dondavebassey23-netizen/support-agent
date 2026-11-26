# uuid is the type of ids
import uuid

# select builds database queries
from sqlalchemy import select

# Session is the type of the database session
from sqlalchemy.orm import Session

# the Product table model
from app.models.product import Product


# list products of one business with paging
def list_products(db: Session, business_id: uuid.UUID, limit: int, offset: int) -> list[Product]:
    # query this business's products, newest first, one page at a time
    stmt = (
        select(Product)
        .where(Product.business_id == business_id)
        .order_by(Product.created_at.desc())
        .limit(limit)
        .offset(offset)
    )
    # run it and return the results as a list
    return list(db.scalars(stmt))


# get one product only if it belongs to this business
def get_product(db: Session, business_id: uuid.UUID, product_id: uuid.UUID) -> Product | None:
    # filter by BOTH ids so a product cannot be reached through another business
    stmt = select(Product).where(Product.id == product_id, Product.business_id == business_id)
    # return the match or None
    return db.scalar(stmt)


# create a product for a business
def create_product(db: Session, business_id: uuid.UUID, data: dict) -> Product:
    # build the object; business_id comes from the checked URL, never from the body
    product = Product(business_id=business_id, **data)
    # stage it for saving
    db.add(product)
    # write it to the database
    db.commit()
    # reload it so generated values are filled in
    db.refresh(product)
    # return the saved product
    return product


# update fields on a product
def update_product(db: Session, product: Product, changes: dict) -> Product:
    # set each changed field on the object
    for field, value in changes.items():
        setattr(product, field, value)
    # write the changes
    db.commit()
    # reload it so updated_at is fresh
    db.refresh(product)
    # return the updated product
    return product


# delete a product
def delete_product(db: Session, product: Product) -> None:
    # stage the deletion
    db.delete(product)
    # write it to the database
    db.commit()