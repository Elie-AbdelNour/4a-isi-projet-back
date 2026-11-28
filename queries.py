from fastapi import HTTPException, status
from sqlmodel import Session

from models.menu import Menu
from models.product import Product


def get_product(session: Session, product_id: int):
    product = session.get(Product, product_id)
    if not product or product.is_deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found",
        )
    return product


def get_menu(session: Session, menu_id: int):
    menu = session.get(Menu, menu_id)
    if not menu or menu.is_deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Menu not found",
        )
    return menu
