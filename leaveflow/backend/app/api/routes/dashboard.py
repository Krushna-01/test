from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from typing import Optional
from datetime import date, timedelta

from ...core.database import get_db
from ...core.security import get_current_user
from ...models.models import (
    Employee, LeaveApplication, LeaveBalance, LeaveType, Holiday, Notification
)

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/admin")
def admin_dashboard(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    today = date.today()
    year = today.year

    total_employees = db.query(Employee).filter(Employee.is_active == True).count()
    on_leave_today = db.query(LeaveApplication).filter(
        LeaveApplication.status == "approved",
        LeaveApplication.from_date <= today,
        LeaveApplication.to_date >= today,
    ).count()
    pending_approvals = db.query(LeaveApplication).filter(
        LeaveApplication.status == "pending"
    ).count()
    total_leave_types = db.query(LeaveType).filter(LeaveType.is_active == True).count()

    # Monthly leave stats for current year
    monthly_stats = []
    months = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
    for month in range(1, 13):
        count = db.query(LeaveApplication).filter(
            LeaveApplication.status == "approved",
            func.extract("year", LeaveApplication.from_date) == year,
            func.extract("month", LeaveApplication.from_date) == month,
        ).count()
        monthly_stats.append({"month": months[month - 1], "count": count})

    # Leave type breakdown
    leave_breakdown = []
    for lt in db.query(LeaveType).filter(LeaveType.is_active == True).all():
        count = db.query(LeaveApplication).filter(
            LeaveApplication.leave_type_id == lt.id,
            LeaveApplication.status == "approved",
            func.extract("year", LeaveApplication.from_date) == year,
        ).count()
        leave_breakdown.append({"name": lt.name, "count": count, "color": lt.color})

    # Department leave stats
    from ...models.models import Department
    dept_stats = []
    for dept in db.query(Department).filter(Department.is_active == True).all():
        emp_ids = [e.id for e in db.query(Employee).filter(
            Employee.department_id == dept.id, Employee.is_active == True
        ).all()]
        count = db.query(LeaveApplication).filter(
            LeaveApplication.employee_id.in_(emp_ids),
            LeaveApplication.status == "approved",
            func.extract("year", LeaveApplication.from_date) == year,
        ).count() if emp_ids else 0
        dept_stats.append({"department": dept.name, "count": count})

    # Recent applications
    recent = db.query(LeaveApplication).order_by(
        LeaveApplication.created_at.desc()
    ).limit(5).all()
    recent_list = []
    for a in recent:
        if a.employee and a.leave_type:
            recent_list.append({
                "id": a.id,
                "application_number": a.application_number,
                "employee_name": a.employee.full_name,
                "leave_type": a.leave_type.name,
                "from_date": str(a.from_date),
                "to_date": str(a.to_date),
                "total_days": a.total_days,
                "status": a.status,
            })

    # Upcoming holidays
    upcoming_holidays = db.query(Holiday).filter(
        Holiday.date >= today,
        Holiday.date <= today + timedelta(days=30),
    ).order_by(Holiday.date.asc()).limit(5).all()

    return {
        "stats": {
            "total_employees": total_employees,
            "on_leave_today": on_leave_today,
            "pending_approvals": pending_approvals,
            "total_leave_types": total_leave_types,
        },
        "monthly_stats": monthly_stats,
        "leave_breakdown": leave_breakdown,
        "department_stats": dept_stats,
        "recent_applications": recent_list,
        "upcoming_holidays": [
            {"name": h.name, "date": str(h.date), "type": h.holiday_type}
            for h in upcoming_holidays
        ],
    }


@router.get("/employee")
def employee_dashboard(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    emp = current_user.employee
    if not emp:
        return {"error": "No employee profile"}

    today = date.today()
    year = today.year

    # Leave balances
    balances = db.query(LeaveBalance).filter(
        LeaveBalance.employee_id == emp.id,
        LeaveBalance.year == year,
    ).all()

    balance_list = []
    for b in balances:
        lt = b.leave_type
        if lt and lt.is_active:
            balance_list.append({
                "leave_type": lt.name,
                "code": lt.code,
                "color": lt.color,
                "total": b.total_entitled,
                "used": b.used,
                "available": b.available,
                "carried_forward": b.carried_forward,
            })

    # My recent leaves
    recent_leaves = db.query(LeaveApplication).filter(
        LeaveApplication.employee_id == emp.id,
    ).order_by(LeaveApplication.created_at.desc()).limit(5).all()

    # Upcoming leaves
    upcoming = db.query(LeaveApplication).filter(
        LeaveApplication.employee_id == emp.id,
        LeaveApplication.status == "approved",
        LeaveApplication.from_date >= today,
    ).order_by(LeaveApplication.from_date.asc()).limit(3).all()

    # Pending applications
    pending_count = db.query(LeaveApplication).filter(
        LeaveApplication.employee_id == emp.id,
        LeaveApplication.status == "pending",
    ).count()

    # Upcoming holidays
    upcoming_holidays = db.query(Holiday).filter(
        Holiday.date >= today,
        Holiday.date <= today + timedelta(days=30),
        Holiday.is_optional == False,
    ).order_by(Holiday.date.asc()).limit(5).all()

    return {
        "employee": {
            "id": emp.id,
            "employee_id": emp.employee_id,
            "full_name": emp.full_name,
            "designation": emp.designation,
            "department": emp.department.name if emp.department else None,
        },
        "leave_balances": balance_list,
        "recent_leaves": [
            {
                "id": a.id,
                "application_number": a.application_number,
                "leave_type": a.leave_type.name if a.leave_type else "",
                "color": a.leave_type.color if a.leave_type else "#6366f1",
                "from_date": str(a.from_date),
                "to_date": str(a.to_date),
                "total_days": a.total_days,
                "status": a.status,
            }
            for a in recent_leaves
        ],
        "upcoming_leaves": [
            {
                "leave_type": a.leave_type.name if a.leave_type else "",
                "from_date": str(a.from_date),
                "to_date": str(a.to_date),
                "total_days": a.total_days,
            }
            for a in upcoming
        ],
        "pending_count": pending_count,
        "upcoming_holidays": [
            {"name": h.name, "date": str(h.date), "type": h.holiday_type}
            for h in upcoming_holidays
        ],
    }


@router.get("/manager")
def manager_dashboard(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    emp = current_user.employee
    if not emp:
        return {}

    today = date.today()
    subordinate_ids = [r.id for r in emp.direct_reports]

    team_size = len(subordinate_ids)
    on_leave_today = db.query(LeaveApplication).filter(
        LeaveApplication.employee_id.in_(subordinate_ids),
        LeaveApplication.status == "approved",
        LeaveApplication.from_date <= today,
        LeaveApplication.to_date >= today,
    ).count() if subordinate_ids else 0

    pending = db.query(LeaveApplication).filter(
        LeaveApplication.first_approver_id == emp.id,
        LeaveApplication.status == "pending",
        LeaveApplication.first_approver_status == None,
    ).count()

    # Team leaves this month
    month_start = today.replace(day=1)
    month_leaves = db.query(LeaveApplication).filter(
        LeaveApplication.employee_id.in_(subordinate_ids),
        LeaveApplication.status == "approved",
        LeaveApplication.from_date >= month_start,
    ).all() if subordinate_ids else []

    team_on_leave = []
    if subordinate_ids:
        on_leave_apps = db.query(LeaveApplication).filter(
            LeaveApplication.employee_id.in_(subordinate_ids),
            LeaveApplication.status == "approved",
            LeaveApplication.from_date <= today,
            LeaveApplication.to_date >= today,
        ).all()
        for a in on_leave_apps:
            team_on_leave.append({
                "employee": a.employee.full_name if a.employee else "",
                "leave_type": a.leave_type.name if a.leave_type else "",
                "from_date": str(a.from_date),
                "to_date": str(a.to_date),
            })

    # Pending approval list
    pending_apps = db.query(LeaveApplication).filter(
        LeaveApplication.first_approver_id == emp.id,
        LeaveApplication.status == "pending",
    ).order_by(LeaveApplication.created_at.asc()).limit(5).all()

    return {
        "stats": {
            "team_size": team_size,
            "on_leave_today": on_leave_today,
            "pending_approvals": pending,
        },
        "team_on_leave": team_on_leave,
        "pending_applications": [
            {
                "id": a.id,
                "application_number": a.application_number,
                "employee_name": a.employee.full_name if a.employee else "",
                "leave_type": a.leave_type.name if a.leave_type else "",
                "from_date": str(a.from_date),
                "to_date": str(a.to_date),
                "total_days": a.total_days,
                "reason": a.reason,
            }
            for a in pending_apps
        ],
        "month_leave_count": len(month_leaves),
    }
