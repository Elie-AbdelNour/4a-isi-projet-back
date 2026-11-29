from datetime import date

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from auth import CurrentUser, require_admin
from config import SessionDep
from dto.order import OrderCreate, OrderPublic, OrderStatusUpdate
from models.closure_day import ClosureDay
from models.order import Order, OrderLine, OrderStatus
from models.product import Product
from queries import get_menu, get_product

router = APIRouter()


def get_order(session: Session, order_id: int):
    order = session.get(Order, order_id)
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found",
        )
    return order


def take_stock(product: Product, quantity: int):
    if product.is_deleted or not product.is_available or product.stock < quantity:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"{product.name} is not available",
        )
    product.stock -= quantity


def restore_stock(order: Order):
    for line in order.lines:
        if line.product:
            line.product.stock += line.quantity
        else:
            for item in line.menu.items:
                item.product.stock += item.quantity * line.quantity


def close_order(session: Session, order: Order, new_status: OrderStatus):
    if order.status != OrderStatus.PENDING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Order is not pending",
        )

    if new_status == OrderStatus.CANCELLED:
        restore_stock(order)

    order.status = new_status
    session.add(order)
    session.commit()
    session.refresh(order)
    return order


# nothing is committed if an HTTPException is raised, so a failing line cancels the whole order
@router.post("/orders", status_code=status.HTTP_201_CREATED, response_model=OrderPublic)
def create_order(data: OrderCreate, user: CurrentUser, session: SessionDep):
    if data.pickup_date < date.today():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="pickup_date is in the past",
        )

    if session.get(ClosureDay, data.pickup_date):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Closed on this day",
        )

    order = Order(user_id=user.id, pickup_date=data.pickup_date)

    for line in data.lines:
        if (line.product_id is None) == (line.menu_id is None):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Each line needs either a product_id or a menu_id",
            )

        if line.product_id:
            product = get_product(session, line.product_id)
            take_stock(product, line.quantity)
            price = product.price_cents
        else:
            menu = get_menu(session, line.menu_id)
            if not any(a.start_date <= data.pickup_date <= a.end_date for a in menu.availabilities):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"{menu.name} is not available on this day",
                )
            for item in menu.items:
                take_stock(item.product, item.quantity * line.quantity)
            price = menu.price_cents

        order.lines.append(OrderLine(
            product_id=line.product_id,
            menu_id=line.menu_id,
            quantity=line.quantity,
            unit_price_cents=price,
        ))

    session.add(order)
    session.commit()
    session.refresh(order)
    return order


@router.get("/me/orders", response_model=list[OrderPublic])
def list_my_orders(user: CurrentUser, session: SessionDep):
    return session.exec(select(Order).where(Order.user_id == user.id).order_by(Order.id.desc())).all()


@router.post("/orders/{order_id}/cancel", response_model=OrderPublic)
def cancel_order(order_id: int, user: CurrentUser, session: SessionDep):
    order = get_order(session, order_id)
    if order.user_id != user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found",
        )

    if order.pickup_date < date.today():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Too late to cancel",
        )

    return close_order(session, order, OrderStatus.CANCELLED)


@router.get("/orders", response_model=list[OrderPublic], dependencies=[Depends(require_admin)])
def list_orders(session: SessionDep, pickup_date: date | None = None):
    statement = select(Order).order_by(Order.pickup_date)
    if pickup_date:
        statement = statement.where(Order.pickup_date == pickup_date)
    return session.exec(statement).all()


@router.patch("/orders/{order_id}", response_model=OrderPublic, dependencies=[Depends(require_admin)])
def update_order_status(order_id: int, data: OrderStatusUpdate, session: SessionDep):
    if data.status == OrderStatus.PENDING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="An order can't be set back to pending",
        )

    order = get_order(session, order_id)
    return close_order(session, order, data.status)
