from fastapi import HTTPException, status
from sqlmodel import Session

from models.product import Product


def get_product(session: Session, product_id: int):
    product = session.get(Product, product_id)
    if not product or product.is_deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found",
        )
    return product
