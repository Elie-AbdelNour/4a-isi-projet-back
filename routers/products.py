from fastapi import APIRouter, Depends, status
from sqlmodel import not_, select

from auth import require_admin
from config import SessionDep
from dto.product import ProductCreate, ProductUpdate
from models.product import Product
from queries import get_product

router = APIRouter(prefix="/products")


@router.get("")
def list_products(session: SessionDep):
    return session.exec(select(Product).where(not_(Product.is_deleted))).all()


@router.get("/{product_id}")
def read_product(product_id: int, session: SessionDep):
    return get_product(session, product_id)


@router.post("", status_code=status.HTTP_201_CREATED, dependencies=[Depends(require_admin)])
def create_product(data: ProductCreate, session: SessionDep):
    product = Product.model_validate(data)
    session.add(product)
    session.commit()
    session.refresh(product)
    return product


# https://fastapi.tiangolo.com/tutorial/sql-databases/#update-a-hero-with-heroupdate
@router.patch("/{product_id}", dependencies=[Depends(require_admin)])
def update_product(product_id: int, data: ProductUpdate, session: SessionDep):
    product = get_product(session, product_id)
    product.sqlmodel_update(data.model_dump(exclude_unset=True))
    session.add(product)
    session.commit()
    session.refresh(product)
    return product


# soft delete, past orders still reference the product
@router.delete("/{product_id}", dependencies=[Depends(require_admin)])
def delete_product(product_id: int, session: SessionDep):
    product = get_product(session, product_id)
    product.is_deleted = True
    session.add(product)
    session.commit()
    return {}
