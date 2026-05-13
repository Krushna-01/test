from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import or_
from typing import List, Optional
import os, uuid, shutil
from datetime import date

from ...core.database import get_db
from ...core.security import get_current_user, require_roles, hash_password
from ...models.models import Employee, User, Department, LeaveBalance, LeaveType
from ...schemas.employee import EmployeeCreate, EmployeeUpdate, EmployeeOut, EmployeeListItem
from ...core.config import settings

router = APIRouter(prefix="/employees", tags=["Employees"])


def _next_employee_id(db: Session) -> str:
    count = db.query(Employee).count()
    return f"EMP{str(count + 1).zfill(4)}"


def _init_leave_balances(db: Session, employee_id: int):
    year = date.today().year
    leave_types = db.query(LeaveType).filter(LeaveType.is_active == True).all()
    for lt in leave_types:
        existing = db.query(LeaveBalance).filter(
            LeaveBalance.employee_id == employee_id,
            LeaveBalance.leave_type_id == lt.id,
            LeaveBalance.year == year,
        ).first()
        if not existing:
            db.add(LeaveBalance(
                employee_id=employee_id,
                leave_type_id=lt.id,
                year=year,
                total_entitled=lt.max_days_per_year,
            ))
    db.commit()


@router.get("/", response_model=List[EmployeeListItem])
def list_employees(
    search: Optional[str] = Query(None),
    employee_id: Optional[str] = Query(None),
    department_id: Optional[int] = Query(None),
    is_active: Optional[bool] = Query(None),
    employment_type: Optional[str] = Query(None),
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    q = db.query(Employee).options(
        joinedload(Employee.department),
        joinedload(Employee.reporting_manager),
    )
    if search:
        q = q.filter(
            or_(
                Employee.full_name.ilike(f"%{search}%"),
                Employee.email.ilike(f"%{search}%"),
                Employee.employee_id.ilike(f"%{search}%"),
                Employee.designation.ilike(f"%{search}%"),
            )
        )
    if employee_id:
        q = q.filter(Employee.employee_id == employee_id)
    if department_id:
        q = q.filter(Employee.department_id == department_id)
    if is_active is not None:
        q = q.filter(Employee.is_active == is_active)
    if employment_type:
        q = q.filter(Employee.employment_type == employment_type)

    # Managers see only their direct reports
    if current_user.role == "manager" and current_user.employee:
        q = q.filter(Employee.reporting_manager_id == current_user.employee.id)
    # Employees see only themselves
    elif current_user.role == "employee":
        q = q.filter(Employee.user_id == current_user.id)

    emps = q.offset(skip).limit(limit).all()
    result = []
    for e in emps:
        item = EmployeeListItem.model_validate(e)
        if e.user:
            item.role = e.user.role
        result.append(item)
    return result


@router.get("/{emp_id}", response_model=EmployeeOut)
def get_employee(
    emp_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    emp = db.query(Employee).options(
        joinedload(Employee.department),
        joinedload(Employee.reporting_manager),
    ).filter(Employee.id == emp_id).first()
    if not emp:
        raise HTTPException(status_code=404, detail="Employee not found")
    result = EmployeeOut.model_validate(emp)
    if emp.user:
        result.role = emp.user.role
    return result


@router.post("/", response_model=EmployeeOut)
def create_employee(
    body: EmployeeCreate,
    db: Session = Depends(get_db),
    _=Depends(require_roles("admin", "hr")),
):
    if db.query(Employee).filter(Employee.email == body.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")

    # Create user account
    user = User(
        email=body.email,
        hashed_password=hash_password(body.password),
        role=body.role,
    )
    db.add(user)
    db.flush()

    emp_data = body.model_dump(exclude={"password", "role"})
    emp = Employee(
        **emp_data,
        employee_id=_next_employee_id(db),
        user_id=user.id,
    )
    db.add(emp)
    db.commit()
    db.refresh(emp)
    _init_leave_balances(db, emp.id)

    result = EmployeeOut.model_validate(emp)
    result.role = user.role
    return result


@router.put("/{emp_id}", response_model=EmployeeOut)
def update_employee(
    emp_id: int,
    body: EmployeeUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("admin", "hr")),
):
    emp = db.query(Employee).filter(Employee.id == emp_id).first()
    if not emp:
        raise HTTPException(status_code=404, detail="Employee not found")
    update_data = body.model_dump(exclude_unset=True)
    role = update_data.pop("role", None)
    for k, v in update_data.items():
        setattr(emp, k, v)
    if role and emp.user:
        emp.user.role = role
    db.commit()
    db.refresh(emp)
    result = EmployeeOut.model_validate(emp)
    if emp.user:
        result.role = emp.user.role
    return result


@router.delete("/{emp_id}")
def deactivate_employee(
    emp_id: int,
    db: Session = Depends(get_db),
    _=Depends(require_roles("admin")),
):
    emp = db.query(Employee).filter(Employee.id == emp_id).first()
    if not emp:
        raise HTTPException(status_code=404, detail="Employee not found")
    emp.is_active = False
    if emp.user:
        emp.user.is_active = False
    db.commit()
    return {"message": "Employee deactivated"}


@router.post("/{emp_id}/upload-photo")
def upload_photo(
    emp_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    emp = db.query(Employee).filter(Employee.id == emp_id).first()
    if not emp:
        raise HTTPException(status_code=404, detail="Employee not found")

    os.makedirs(f"{settings.UPLOAD_DIR}/photos", exist_ok=True)
    ext = file.filename.rsplit(".", 1)[-1] if "." in file.filename else "jpg"
    fname = f"{uuid.uuid4()}.{ext}"
    path = f"{settings.UPLOAD_DIR}/photos/{fname}"
    with open(path, "wb") as f:
        shutil.copyfileobj(file.file, f)
    emp.profile_picture = path
    db.commit()
    return {"path": path}
