from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from ...core.database import get_db
from ...core.security import get_current_user, require_roles
from ...models.models import LeaveType, LeaveBalance
from ...schemas.leave import LeaveTypeCreate, LeaveTypeUpdate, LeaveTypeOut

router = APIRouter(prefix="/leave-types", tags=["Leave Types"])


@router.get("/", response_model=List[LeaveTypeOut])
def list_leave_types(
    include_inactive: bool = False,
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    q = db.query(LeaveType)
    if not include_inactive:
        q = q.filter(LeaveType.is_active == True)
    return q.all()


@router.get("/{lt_id}", response_model=LeaveTypeOut)
def get_leave_type(lt_id: int, db: Session = Depends(get_db), _=Depends(get_current_user)):
    lt = db.query(LeaveType).filter(LeaveType.id == lt_id).first()
    if not lt:
        raise HTTPException(status_code=404, detail="Leave type not found")
    return lt


@router.post("/", response_model=LeaveTypeOut)
def create_leave_type(
    body: LeaveTypeCreate,
    db: Session = Depends(get_db),
    _=Depends(require_roles("admin", "hr")),
):
    if db.query(LeaveType).filter(LeaveType.code == body.code).first():
        raise HTTPException(status_code=400, detail="Leave type code already exists")
    lt = LeaveType(**body.model_dump())
    db.add(lt)
    db.commit()
    db.refresh(lt)
    return lt


@router.put("/{lt_id}", response_model=LeaveTypeOut)
def update_leave_type(
    lt_id: int,
    body: LeaveTypeUpdate,
    db: Session = Depends(get_db),
    _=Depends(require_roles("admin", "hr")),
):
    lt = db.query(LeaveType).filter(LeaveType.id == lt_id).first()
    if not lt:
        raise HTTPException(status_code=404, detail="Leave type not found")
    for k, v in body.model_dump(exclude_unset=True).items():
        setattr(lt, k, v)
    db.commit()
    db.refresh(lt)
    return lt


@router.delete("/{lt_id}")
def delete_leave_type(
    lt_id: int,
    db: Session = Depends(get_db),
    _=Depends(require_roles("admin")),
):
    lt = db.query(LeaveType).filter(LeaveType.id == lt_id).first()
    if not lt:
        raise HTTPException(status_code=404, detail="Leave type not found")
    lt.is_active = False
    db.commit()
    return {"message": "Leave type deactivated"}
