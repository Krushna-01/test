from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional
from datetime import date
import io

from ...core.database import get_db
from ...core.security import require_roles
from ...models.models import Employee, LeaveApplication, LeaveBalance, LeaveType, Department

router = APIRouter(prefix="/reports", tags=["Reports"])


def _get_leave_data(db: Session, year: int, dept_id=None, emp_id=None):
    q = db.query(LeaveApplication).filter(
        LeaveApplication.status == "approved",
        func.extract("year", LeaveApplication.from_date) == year,
    )
    if emp_id:
        q = q.filter(LeaveApplication.employee_id == emp_id)
    if dept_id:
        emp_ids = [e.id for e in db.query(Employee).filter(Employee.department_id == dept_id).all()]
        q = q.filter(LeaveApplication.employee_id.in_(emp_ids))
    return q.all()


@router.get("/leave-summary")
def leave_summary(
    year: int = Query(default=None),
    department_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
    _=Depends(require_roles("admin", "hr")),
):
    year = year or date.today().year
    apps = _get_leave_data(db, year, dept_id=department_id)

    # Group by employee
    emp_map = {}
    for a in apps:
        key = a.employee_id
        if key not in emp_map:
            emp = a.employee
            emp_map[key] = {
                "employee_id": emp.employee_id if emp else "",
                "full_name": emp.full_name if emp else "",
                "department": emp.department.name if emp and emp.department else "",
                "designation": emp.designation if emp else "",
                "total_days": 0,
                "by_type": {},
            }
        emp_map[key]["total_days"] += a.total_days
        lt_name = a.leave_type.name if a.leave_type else "Unknown"
        emp_map[key]["by_type"][lt_name] = emp_map[key]["by_type"].get(lt_name, 0) + a.total_days

    return {"year": year, "records": list(emp_map.values()), "total_records": len(emp_map)}


@router.get("/leave-balance")
def leave_balance_report(
    year: int = Query(default=None),
    department_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
    _=Depends(require_roles("admin", "hr")),
):
    year = year or date.today().year
    q = db.query(LeaveBalance).filter(LeaveBalance.year == year)
    if department_id:
        emp_ids = [e.id for e in db.query(Employee).filter(Employee.department_id == department_id).all()]
        q = q.filter(LeaveBalance.employee_id.in_(emp_ids))
    balances = q.all()
    result = []
    for b in balances:
        emp = b.employee
        lt = b.leave_type
        if emp and emp.is_active and lt and lt.is_active:
            result.append({
                "employee_id": emp.employee_id,
                "full_name": emp.full_name,
                "department": emp.department.name if emp.department else "",
                "leave_type": lt.name,
                "total_entitled": b.total_entitled,
                "used": b.used,
                "available": b.available,
                "carried_forward": b.carried_forward,
            })
    return {"year": year, "records": result}


@router.get("/monthly-summary")
def monthly_summary(
    year: int = Query(default=None),
    db: Session = Depends(get_db),
    _=Depends(require_roles("admin", "hr")),
):
    year = year or date.today().year
    months = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
    result = []
    for month in range(1, 13):
        total = db.query(func.sum(LeaveApplication.total_days)).filter(
            LeaveApplication.status == "approved",
            func.extract("year", LeaveApplication.from_date) == year,
            func.extract("month", LeaveApplication.from_date) == month,
        ).scalar() or 0
        count = db.query(LeaveApplication).filter(
            LeaveApplication.status == "approved",
            func.extract("year", LeaveApplication.from_date) == year,
            func.extract("month", LeaveApplication.from_date) == month,
        ).count()
        result.append({"month": months[month - 1], "month_num": month, "applications": count, "total_days": total})
    return {"year": year, "monthly_data": result}


@router.get("/export/excel")
def export_excel(
    year: int = Query(default=None),
    report_type: str = Query(default="leave-summary"),
    department_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
    _=Depends(require_roles("admin", "hr")),
):
    try:
        import openpyxl
        from openpyxl.styles import Font, PatternFill, Alignment
    except ImportError:
        from fastapi import HTTPException
        raise HTTPException(status_code=500, detail="openpyxl not installed")

    year = year or date.today().year
    wb = openpyxl.Workbook()
    ws = wb.active

    header_fill = PatternFill(start_color="4F46E5", end_color="4F46E5", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True)

    if report_type == "leave-summary":
        ws.title = "Leave Summary"
        headers = ["Employee ID", "Full Name", "Department", "Designation", "Total Days"]
        lt_names = [lt.name for lt in db.query(LeaveType).filter(LeaveType.is_active == True).all()]
        headers.extend(lt_names)

        for col, h in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=h)
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center")

        apps = _get_leave_data(db, year, dept_id=department_id)
        emp_map = {}
        for a in apps:
            key = a.employee_id
            if key not in emp_map:
                emp = a.employee
                emp_map[key] = {
                    "employee_id": emp.employee_id if emp else "",
                    "full_name": emp.full_name if emp else "",
                    "department": emp.department.name if emp and emp.department else "",
                    "designation": emp.designation if emp else "",
                    "total_days": 0,
                    "by_type": {n: 0 for n in lt_names},
                }
            emp_map[key]["total_days"] += a.total_days
            lt_name = a.leave_type.name if a.leave_type else "Unknown"
            if lt_name in emp_map[key]["by_type"]:
                emp_map[key]["by_type"][lt_name] += a.total_days

        for row_num, emp_data in enumerate(emp_map.values(), 2):
            ws.cell(row=row_num, column=1, value=emp_data["employee_id"])
            ws.cell(row=row_num, column=2, value=emp_data["full_name"])
            ws.cell(row=row_num, column=3, value=emp_data["department"])
            ws.cell(row=row_num, column=4, value=emp_data["designation"])
            ws.cell(row=row_num, column=5, value=emp_data["total_days"])
            for col, lt_name in enumerate(lt_names, 6):
                ws.cell(row=row_num, column=col, value=emp_data["by_type"].get(lt_name, 0))

    elif report_type == "leave-balance":
        ws.title = "Leave Balance"
        headers = ["Employee ID", "Full Name", "Department", "Leave Type", "Entitled", "Used", "Available", "Carry Forward"]
        for col, h in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=h)
            cell.fill = header_fill
            cell.font = header_font

        q = db.query(LeaveBalance).filter(LeaveBalance.year == year)
        if department_id:
            emp_ids = [e.id for e in db.query(Employee).filter(Employee.department_id == department_id).all()]
            q = q.filter(LeaveBalance.employee_id.in_(emp_ids))

        for row_num, b in enumerate(q.all(), 2):
            emp = b.employee
            lt = b.leave_type
            if emp and emp.is_active and lt and lt.is_active:
                ws.cell(row=row_num, column=1, value=emp.employee_id)
                ws.cell(row=row_num, column=2, value=emp.full_name)
                ws.cell(row=row_num, column=3, value=emp.department.name if emp.department else "")
                ws.cell(row=row_num, column=4, value=lt.name)
                ws.cell(row=row_num, column=5, value=b.total_entitled)
                ws.cell(row=row_num, column=6, value=b.used)
                ws.cell(row=row_num, column=7, value=b.available)
                ws.cell(row=row_num, column=8, value=b.carried_forward)

    for col in ws.columns:
        max_len = max((len(str(cell.value or "")) for cell in col), default=10)
        ws.column_dimensions[col[0].column_letter].width = min(max_len + 4, 40)

    stream = io.BytesIO()
    wb.save(stream)
    stream.seek(0)
    return StreamingResponse(
        stream,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename=leaveflow_{report_type}_{year}.xlsx"},
    )
