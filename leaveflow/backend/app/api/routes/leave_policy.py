from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from typing import List
from ...core.database import get_db
from ...core.security import require_roles
from ...models.models import LeavePolicy, LeaveType
from ...schemas.leave import LeavePolicyCreate, LeavePolicyUpdate, LeavePolicyOut

router = APIRouter(prefix="/leave-policy", tags=["Leave Policy"])


@router.get("/", response_model=List[LeavePolicyOut])
def list_policies(db: Session = Depends(get_db), _=Depends(require_roles("admin", "hr"))):
    return db.query(LeavePolicy).options(joinedload(LeavePolicy.leave_type)).filter(
        LeavePolicy.is_active == True
    ).all()


@router.post("/", response_model=LeavePolicyOut)
def create_policy(
    body: LeavePolicyCreate,
    db: Session = Depends(get_db),
    _=Depends(require_roles("admin", "hr")),
):
    lt = db.query(LeaveType).filter(LeaveType.id == body.leave_type_id).first()
    if not lt:
        raise HTTPException(status_code=404, detail="Leave type not found")
    policy = LeavePolicy(**body.model_dump())
    db.add(policy)
    db.commit()
    db.refresh(policy)
    return db.query(LeavePolicy).options(joinedload(LeavePolicy.leave_type)).filter(
        LeavePolicy.id == policy.id
    ).first()


@router.put("/{pid}", response_model=LeavePolicyOut)
def update_policy(
    pid: int,
    body: LeavePolicyUpdate,
    db: Session = Depends(get_db),
    _=Depends(require_roles("admin", "hr")),
):
    policy = db.query(LeavePolicy).filter(LeavePolicy.id == pid).first()
    if not policy:
        raise HTTPException(status_code=404, detail="Policy not found")
    for k, v in body.model_dump(exclude_unset=True).items():
        setattr(policy, k, v)
    db.commit()
    db.refresh(policy)
    return db.query(LeavePolicy).options(joinedload(LeavePolicy.leave_type)).filter(
        LeavePolicy.id == policy.id
    ).first()


@router.delete("/{pid}")
def delete_policy(
    pid: int,
    db: Session = Depends(get_db),
    _=Depends(require_roles("admin")),
):
    policy = db.query(LeavePolicy).filter(LeavePolicy.id == pid).first()
    if not policy:
        raise HTTPException(status_code=404, detail="Policy not found")
    policy.is_active = False
    db.commit()
    return {"message": "Policy deleted"}
