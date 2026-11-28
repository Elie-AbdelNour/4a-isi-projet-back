from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, not_, select

from auth import require_admin
from config import SessionDep
from dto.menu import AvailabilityCreate, MenuCreate, MenuItemCreate, MenuPublic, MenuUpdate
from models.menu import Menu, MenuAvailability, MenuItem
from queries import get_menu, get_product

router = APIRouter(prefix="/menus")


def build_items(session: Session, items: list[MenuItemCreate]):
    product_ids = [item.product_id for item in items]
    if len(product_ids) != len(set(product_ids)):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Same product twice in the menu",
        )

    for item in items:
        get_product(session, item.product_id)
    return [MenuItem(product_id=item.product_id, quantity=item.quantity) for item in items]


@router.get("", response_model=list[MenuPublic])
def list_menus(session: SessionDep):
    return session.exec(select(Menu).where(not_(Menu.is_deleted))).all()


@router.get("/{menu_id}", response_model=MenuPublic)
def read_menu(menu_id: int, session: SessionDep):
    return get_menu(session, menu_id)


@router.post("", status_code=status.HTTP_201_CREATED, response_model=MenuPublic, dependencies=[Depends(require_admin)])
def create_menu(data: MenuCreate, session: SessionDep):
    menu = Menu(
        name=data.name,
        description=data.description,
        price_cents=data.price_cents,
        items=build_items(session, data.items),
    )
    session.add(menu)
    session.commit()
    session.refresh(menu)
    return menu


@router.patch("/{menu_id}", response_model=MenuPublic, dependencies=[Depends(require_admin)])
def update_menu(menu_id: int, data: MenuUpdate, session: SessionDep):
    menu = get_menu(session, menu_id)
    menu.sqlmodel_update(data.model_dump(exclude_unset=True, exclude={"items"}))
    if data.items is not None:
        menu.items = build_items(session, data.items)

    session.add(menu)
    session.commit()
    session.refresh(menu)
    return menu


# soft delete, past orders still reference the menu
@router.delete("/{menu_id}", dependencies=[Depends(require_admin)])
def delete_menu(menu_id: int, session: SessionDep):
    menu = get_menu(session, menu_id)
    menu.is_deleted = True
    session.add(menu)
    session.commit()
    return {}


@router.post("/{menu_id}/availabilities", status_code=status.HTTP_201_CREATED, response_model=MenuPublic, dependencies=[Depends(require_admin)])
def add_availability(menu_id: int, data: AvailabilityCreate, session: SessionDep):
    menu = get_menu(session, menu_id)
    if data.end_date < data.start_date:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="end_date must be after start_date",
        )

    session.add(MenuAvailability(menu_id=menu.id, start_date=data.start_date, end_date=data.end_date))
    session.commit()
    session.refresh(menu)
    return menu


@router.delete("/{menu_id}/availabilities/{availability_id}", dependencies=[Depends(require_admin)])
def delete_availability(menu_id: int, availability_id: int, session: SessionDep):
    availability = session.get(MenuAvailability, availability_id)
    if not availability or availability.menu_id != menu_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Availability not found",
        )

    session.delete(availability)
    session.commit()
    return {}
