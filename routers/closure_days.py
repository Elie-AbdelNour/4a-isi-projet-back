from datetime import date

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import select

from auth import require_admin
from config import SessionDep
from dto.closure_day import ClosureDayCreate
from models.closure_day import ClosureDay

router = APIRouter(prefix="/closures")


@router.get("")
def list_closure_days(session: SessionDep):
    return session.exec(select(ClosureDay).order_by(ClosureDay.day)).all()


@router.post("", status_code=status.HTTP_201_CREATED, dependencies=[Depends(require_admin)])
def create_closure_day(data: ClosureDayCreate, session: SessionDep):
    if session.get(ClosureDay, data.day):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Already closed on this day",
        )

    closure_day = ClosureDay.model_validate(data)
    session.add(closure_day)
    session.commit()
    session.refresh(closure_day)
    return closure_day


@router.delete("/{day}", dependencies=[Depends(require_admin)])
def delete_closure_day(day: date, session: SessionDep):
    closure_day = session.get(ClosureDay, day)
    if not closure_day:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Closure day not found",
        )

    session.delete(closure_day)
    session.commit()
    return {}
