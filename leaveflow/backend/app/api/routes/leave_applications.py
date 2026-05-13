from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File, BackgroundTasks
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import and_, or_
from typing import List, Optional
from datetime import date, datetime
import os, uuid, shutil

from ...core.database import get_db
from ...core.security import get_current_user, require_roles
from ...models.models import (
    LeaveApplication, LeaveBalance, LeaveType, Employee,
    Notification, Holiday, AuditLog
)
from ...schemas.leave import (
    LeaveApplicationCreate, LeaveApprovalRequest, LeaveCancelRequest,
    LeaveApplicationOut
)
from ...core.config import settings

router = APIRouter(prefix="/leave-applications", tags=["Leave Applications"])


def _next_app_number(db: Session) -> str:
    count = db.query(LeaveApplication).count()
    today = date.today()
    return f"LA{today.year}{str(count + 1).zfill(5)}"


def _count_working_days(from_date: date, to_date: date, db: Session) -> float:
    """Count working days excluding weekends and holidays."""
    from datetime import timedelta
    holidays = {
        h.date for h in db.query(Holiday).filter(
            Holiday.date >= from_date,
            Holiday.date <= to_date,
            Holiday.is_optional == False,
        ).all()
    }
    count = 0
    current = from_date
    while current <= to_date:
        if current.weekday() < 5 and current not in holidays:
            count += 1
        current += timedelta(days=1)
    return float(count)


def _notify(db: Session, user_id: int, title: str, message: str,
            ntype: str = "info", related_id: int = None):
    db.add(Notification(
        user_id=user_id,
        title=title,
        message=message,
        type=ntype,
        related_type="leave_application",
        related_id=related_id,
    ))


def _get_employee_query_options():
    return [
        joinedload(LeaveApplication.employee),
        joinedload(LeaveApplication.leave_type),
        joinedload(LeaveApplication.first_approver),
        joinedload(LeaveApplication.second_approver),
    ]


@router.get("/", response_model=List[LeaveApplicationOut])
def list_applications(
    status: Optional[str] = Query(None),
    employee_id: Optional[int] = Query(None),
    leave_type_id: Optional[int] = Query(None),
    from_date: Optional[date] = Query(None),
    to_date: Optional[date] = Query(None),
    year: Optional[int] = Query(None),
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    q = db.query(LeaveApplication).options(*_get_employee_query_options())

    # Role-based filtering
    if current_user.role == "employee":
        emp = current_user.employee
        if not emp:
            return []
        q = q.filter(LeaveApplication.employee_id == emp.id)
    elif current_user.role == "manager":
        emp = current_user.employee
        if emp:
            subordinate_ids = [r.id for r in emp.direct_reports]
            q = q.filter(
                or_(
                    LeaveApplication.employee_id == emp.id,
                    LeaveApplication.employee_id.in_(subordinate_ids),
                )
            )
    # hr/admin see all but can filter by employee_id

    if employee_id:
        q = q.filter(LeaveApplication.employee_id == employee_id)
    if status:
        q = q.filter(LeaveApplication.status == status)
    if leave_type_id:
        q = q.filter(LeaveApplication.leave_type_id == leave_type_id)
    if from_date:
        q = q.filter(LeaveApplication.from_date >= from_date)
    if to_date:
        q = q.filter(LeaveApplication.to_date <= to_date)
    if year:
        q = q.filter(LeaveApplication.from_date >= date(year, 1, 1),
                     LeaveApplication.from_date <= date(year, 12, 31))

    return q.order_by(LeaveApplication.created_at.desc()).offset(skip).limit(limit).all()


@router.get("/pending-for-me", response_model=List[LeaveApplicationOut])
def pending_for_me(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """Returns applications that need MY approval action."""
    emp = current_user.employee
    if not emp:
        return []
    q = db.query(LeaveApplication).options(*_get_employee_query_options())
    if current_user.role in ("manager",):
        q = q.filter(
            LeaveApplication.first_approver_id == emp.id,
            LeaveApplication.first_approver_status == None,
            LeaveApplication.status == "pending",
        )
    elif current_user.role in ("hr", "admin"):
        q = q.filter(
            or_(
                LeaveApplication.status == "pending",
                and_(
                    LeaveApplication.first_approver_status == "approved",
                    LeaveApplication.second_approver_status == None,
                ),
            )
        )
    return q.order_by(LeaveApplication.created_at.asc()).all()


@router.get("/{app_id}", response_model=LeaveApplicationOut)
def get_application(
    app_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    app = db.query(LeaveApplication).options(*_get_employee_query_options()).filter(
        LeaveApplication.id == app_id
    ).first()
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")
    return app


@router.post("/", response_model=LeaveApplicationOut)
def apply_leave(
    body: LeaveApplicationCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    emp = current_user.employee
    if not emp:
        raise HTTPException(status_code=400, detail="No employee profile found")

    if body.from_date > body.to_date:
        raise HTTPException(status_code=400, detail="From date must be before to date")

    lt = db.query(LeaveType).filter(LeaveType.id == body.leave_type_id, LeaveType.is_active == True).first()
    if not lt:
        raise HTTPException(status_code=404, detail="Leave type not found")

    # Gender restriction
    if lt.applicable_gender and lt.applicable_gender != emp.gender:
        raise HTTPException(status_code=400, detail=f"This leave type is for {lt.applicable_gender} employees only")

    total_days = _count_working_days(body.from_date, body.to_date, db)
    if total_days == 0:
        raise HTTPException(status_code=400, detail="No working days in the selected date range")

    # Check balance
    year = body.from_date.year
    balance = db.query(LeaveBalance).filter(
        LeaveBalance.employee_id == emp.id,
        LeaveBalance.leave_type_id == lt.id,
        LeaveBalance.year == year,
    ).first()
    if balance and lt.max_days_per_year > 0:
        if balance.available < total_days:
            raise HTTPException(
                status_code=400,
                detail=f"Insufficient balance. Available: {balance.available}, Requested: {total_days}",
            )

    # Check overlapping approved/pending applications
    overlap = db.query(LeaveApplication).filter(
        LeaveApplication.employee_id == emp.id,
        LeaveApplication.status.in_(["pending", "approved"]),
        LeaveApplication.from_date <= body.to_date,
        LeaveApplication.to_date >= body.from_date,
    ).first()
    if overlap:
        raise HTTPException(status_code=400, detail="You already have a leave application for overlapping dates")

    # Determine first approver (reporting manager)
    first_approver_id = emp.reporting_manager_id

    app = LeaveApplication(
        application_number=_next_app_number(db),
        employee_id=emp.id,
        leave_type_id=lt.id,
        from_date=body.from_date,
        to_date=body.to_date,
        total_days=total_days,
        reason=body.reason,
        status="approved" if lt.auto_approval else "pending",
        first_approver_id=first_approver_id,
        first_approver_status="approved" if lt.auto_approval else None,
    )
    db.add(app)

    # If auto-approved, deduct balance
    if lt.auto_approval:
        if balance:
            balance.used += total_days
        app.second_approver_status = "approved"

    db.commit()
    db.refresh(app)

    # Notify manager
    if first_approver_id and not lt.auto_approval:
        mgr = db.query(Employee).filter(Employee.id == first_approver_id).first()
        if mgr and mgr.user:
            _notify(
                db, mgr.user.id,
                "Leave Request",
                f"{emp.full_name} has applied for {lt.name} from {body.from_date} to {body.to_date}",
                "info", app.id,
            )
            db.commit()

    return db.query(LeaveApplication).options(*_get_employee_query_options()).filter(
        LeaveApplication.id == app.id
    ).first()


@router.post("/{app_id}/document")
def upload_document(
    app_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    app = db.query(LeaveApplication).filter(LeaveApplication.id == app_id).first()
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")
    if app.employee.user_id != current_user.id and current_user.role not in ("admin", "hr"):
        raise HTTPException(status_code=403, detail="Forbidden")
    os.makedirs(f"{settings.UPLOAD_DIR}/documents", exist_ok=True)
    ext = file.filename.rsplit(".", 1)[-1] if "." in file.filename else "pdf"
    fname = f"{uuid.uuid4()}.{ext}"
    path = f"{settings.UPLOAD_DIR}/documents/{fname}"
    with open(path, "wb") as f:
        shutil.copyfileobj(file.file, f)
    app.document_path = path
    db.commit()
    return {"path": path}


@router.post("/{app_id}/approve")
def approve_reject(
    app_id: int,
    body: LeaveApprovalRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    if current_user.role not in ("admin", "hr", "manager"):
        raise HTTPException(status_code=403, detail="Not authorized to approve/reject")

    app = db.query(LeaveApplication).options(*_get_employee_query_options()).filter(
        LeaveApplication.id == app_id
    ).first()
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")
    if app.status not in ("pending",):
        raise HTTPException(status_code=400, detail=f"Application is already {app.status}")

    emp = current_user.employee
    now = datetime.utcnow()
    action = body.action.lower()

    if action not in ("approve", "reject"):
        raise HTTPException(status_code=400, detail="Action must be 'approve' or 'reject'")

    is_first_approver = emp and app.first_approver_id == emp.id
    is_second_approver = current_user.role in ("hr", "admin")

    if current_user.role == "manager" and not is_first_approver:
        raise HTTPException(status_code=403, detail="You are not the approver for this application")

    if action == "reject":
        app.status = "rejected"
        if is_first_approver and not app.first_approver_status:
            app.first_approver_status = "rejected"
            app.first_approver_comment = body.comment
            app.first_approved_at = now
        else:
            app.second_approver_id = emp.id if emp else None
            app.second_approver_status = "rejected"
            app.second_approver_comment = body.comment
            app.second_approved_at = now
    else:
        if is_first_approver and not app.first_approver_status:
            app.first_approver_status = "approved"
            app.first_approver_comment = body.comment
            app.first_approved_at = now
            app.status = "pending"  # awaiting second approval
        elif is_second_approver:
            app.second_approver_id = emp.id if emp else None
            app.second_approver_status = "approved"
            app.second_approver_comment = body.comment
            app.second_approved_at = now
            app.status = "approved"
            # Deduct balance
            year = app.from_date.year
            balance = db.query(LeaveBalance).filter(
                LeaveBalance.employee_id == app.employee_id,
                LeaveBalance.leave_type_id == app.leave_type_id,
                LeaveBalance.year == year,
            ).first()
            if balance:
                balance.used += app.total_days

    db.commit()

    # Notify applicant
    emp_obj = app.employee
    if emp_obj and emp_obj.user:
        status_word = "approved" if action == "approve" else "rejected"
        _notify(
            db, emp_obj.user.id,
            f"Leave {status_word.capitalize()}",
            f"Your {app.leave_type.name} from {app.from_date} to {app.to_date} has been {status_word}.",
            "success" if action == "approve" else "error",
            app.id,
        )
        db.commit()

    return {"message": f"Application {action}d successfully", "status": app.status}


@router.post("/{app_id}/cancel")
def cancel_application(
    app_id: int,
    body: LeaveCancelRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    app = db.query(LeaveApplication).options(*_get_employee_query_options()).filter(
        LeaveApplication.id == app_id
    ).first()
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")

    emp = current_user.employee
    is_owner = emp and app.employee_id == emp.id
    is_admin = current_user.role in ("admin", "hr")

    if not is_owner and not is_admin:
        raise HTTPException(status_code=403, detail="Not authorized")
    if app.status not in ("pending", "approved"):
        raise HTTPException(status_code=400, detail=f"Cannot cancel a {app.status} application")

    # Restore balance if was approved
    if app.status == "approved":
        year = app.from_date.year
        balance = db.query(LeaveBalance).filter(
            LeaveBalance.employee_id == app.employee_id,
            LeaveBalance.leave_type_id == app.leave_type_id,
            LeaveBalance.year == year,
        ).first()
        if balance:
            balance.used = max(0, balance.used - app.total_days)

    app.status = "cancelled"
    app.cancelled_at = datetime.utcnow()
    app.cancellation_reason = body.reason
    db.commit()
    return {"message": "Application cancelled"}
