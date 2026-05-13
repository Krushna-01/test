from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date
from ...core.database import get_db
from ...core.security import get_current_user, require_roles
from ...models.models import Holiday
from ...schemas.leave import HolidayCreate, HolidayUpdate, HolidayOut

router = APIRouter(prefix="/holidays", tags=["Holidays"])


@router.get("/", response_model=List[HolidayOut])
def list_holidays(
    year: Optional[int] = Query(None),
    holiday_type: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    q = db.query(Holiday)
    if year:
        q = q.filter(Holiday.year == year)
    if holiday_type:
        q = q.filter(Holiday.holiday_type == holiday_type)
    return q.order_by(Holiday.date.asc()).all()


@router.post("/", response_model=HolidayOut)
def create_holiday(
    body: HolidayCreate,
    db: Session = Depends(get_db),
    _=Depends(require_roles("admin", "hr")),
):
    year = body.year or body.date.year
    h = Holiday(**body.model_dump(), year=year)
    h.year = year
    db.add(h)
    db.commit()
    db.refresh(h)
    return h


@router.put("/{hid}", response_model=HolidayOut)
def update_holiday(
    hid: int,
    body: HolidayUpdate,
    db: Session = Depends(get_db),
    _=Depends(require_roles("admin", "hr")),
):
    h = db.query(Holiday).filter(Holiday.id == hid).first()
    if not h:
        raise HTTPException(status_code=404, detail="Holiday not found")
    for k, v in body.model_dump(exclude_unset=True).items():
        setattr(h, k, v)
    if body.date:
        h.year = body.date.year
    db.commit()
    db.refresh(h)
    return h


@router.delete("/{hid}")
def delete_holiday(
    hid: int,
    db: Session = Depends(get_db),
    _=Depends(require_roles("admin", "hr")),
):
    h = db.query(Holiday).filter(Holiday.id == hid).first()
    if not h:
        raise HTTPException(status_code=404, detail="Holiday not found")
    db.delete(h)
    db.commit()
    return {"message": "Holiday deleted"}


@router.post("/bulk")
def bulk_create_holidays(
    holidays: List[HolidayCreate],
    db: Session = Depends(get_db),
    _=Depends(require_roles("admin", "hr")),
):
    created = []
    for h_data in holidays:
        year = h_data.year or h_data.date.year
        h = Holiday(**h_data.model_dump(), year=year)
        h.year = year
        db.add(h)
        created.append(h)
    db.commit()
    return {"created": len(created)}
