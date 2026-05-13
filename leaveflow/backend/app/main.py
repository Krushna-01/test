from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import os
from datetime import date

from .core.config import settings
from .core.database import engine, SessionLocal
from .models import models as m
from .models.models import (
    ClientGroup, Department, Employee, FilingDepartment, Holiday, LeaveBalance,
    LeaveType, Project, SubDepartment, User
)
from .core.security import hash_password


def _seed_db():
    db = SessionLocal()
    try:
        # Admin user
        if not db.query(User).filter(User.email == "admin@leaveflow.com").first():
            admin = User(
                email="admin@leaveflow.com",
                hashed_password=hash_password("Admin@123"),
                role="admin",
            )
            db.add(admin)
            db.flush()

        # Default departments
        dept_names = ["Engineering", "Human Resources", "Finance", "Operations", "Sales", "Marketing"]
        dept_map = {}
        for name in dept_names:
            code = name[:3].upper()
            dept = db.query(Department).filter(Department.name == name).first()
            if not dept:
                dept = Department(name=name, code=code)
                db.add(dept)
                db.flush()
            dept_map[name] = dept

        # Default leave types
        leave_types_data = [
            {"name": "Vacation Leave",    "code": "VL",  "is_paid": True,  "max_days_per_year": 15, "carry_forward": True,  "max_carry_forward_days": 5,  "color": "#6366f1"},
            {"name": "Sick Leave",        "code": "SL",  "is_paid": True,  "max_days_per_year": 10, "carry_forward": False, "document_required": True, "document_required_after_days": 2, "color": "#ef4444"},
            {"name": "Casual Leave",      "code": "CL",  "is_paid": True,  "max_days_per_year": 6,  "carry_forward": False, "color": "#f59e0b"},
            {"name": "PTO",               "code": "PTO", "is_paid": True,  "max_days_per_year": 5,  "carry_forward": False, "auto_approval": True,  "color": "#10b981"},
            {"name": "Bereavement Leave", "code": "BL",  "is_paid": True,  "max_days_per_year": 3,  "carry_forward": False, "color": "#8b5cf6"},
            {"name": "Maternity Leave",   "code": "ML",  "is_paid": True,  "max_days_per_year": 90, "carry_forward": False, "document_required": True, "applicable_gender": "female", "color": "#ec4899"},
            {"name": "Paternity Leave",   "code": "PL",  "is_paid": True,  "max_days_per_year": 5,  "carry_forward": False, "applicable_gender": "male", "color": "#3b82f6"},
            {"name": "Marriage Leave",    "code": "MAR", "is_paid": True,  "max_days_per_year": 3,  "carry_forward": False, "min_service_months": 12, "color": "#f43f5e"},
            {"name": "Study Leave",       "code": "STL", "is_paid": False, "max_days_per_year": 5,  "carry_forward": False, "document_required": True, "color": "#06b6d4"},
            {"name": "Emergency Leave",   "code": "EL",  "is_paid": True,  "max_days_per_year": 2,  "carry_forward": False, "auto_approval": True, "color": "#dc2626"},
            {"name": "Comp Off",          "code": "CO",  "is_paid": True,  "max_days_per_year": 10, "carry_forward": False, "color": "#7c3aed"},
            {"name": "Leave Without Pay", "code": "LWP", "is_paid": False, "max_days_per_year": 30, "carry_forward": False, "color": "#6b7280"},
        ]
        lt_map = {}
        for lt_data in leave_types_data:
            lt = db.query(LeaveType).filter(LeaveType.code == lt_data["code"]).first()
            if not lt:
                lt = LeaveType(**lt_data)
                db.add(lt)
                db.flush()
            lt_map[lt_data["code"]] = lt

        # HR user
        if not db.query(User).filter(User.email == "hr@leaveflow.com").first():
            hr_user = User(
                email="hr@leaveflow.com",
                hashed_password=hash_password("HR@123456"),
                role="hr",
            )
            db.add(hr_user)
            db.flush()

            hr_emp = Employee(
                employee_id="EMP0001",
                user_id=hr_user.id,
                full_name="HR Manager",
                email="hr@leaveflow.com",
                department_id=dept_map["Human Resources"].id,
                designation="HR Manager",
                joining_date=date(2022, 1, 1),
                employment_type="full_time",
                gender="female",
            )
            db.add(hr_emp)
            db.flush()

            # Initialize leave balances for HR
            year = date.today().year
            for lt in db.query(LeaveType).all():
                db.add(LeaveBalance(
                    employee_id=hr_emp.id,
                    leave_type_id=lt.id,
                    year=year,
                    total_entitled=lt.max_days_per_year,
                ))

        # Manager user
        if not db.query(User).filter(User.email == "manager@leaveflow.com").first():
            mgr_user = User(
                email="manager@leaveflow.com",
                hashed_password=hash_password("Manager@123"),
                role="manager",
            )
            db.add(mgr_user)
            db.flush()

            mgr_emp = Employee(
                employee_id="EMP0002",
                user_id=mgr_user.id,
                full_name="Engineering Manager",
                email="manager@leaveflow.com",
                department_id=dept_map["Engineering"].id,
                designation="Engineering Manager",
                joining_date=date(2021, 6, 1),
                employment_type="full_time",
                gender="male",
            )
            db.add(mgr_emp)
            db.flush()

            year = date.today().year
            for lt in db.query(LeaveType).all():
                db.add(LeaveBalance(
                    employee_id=mgr_emp.id,
                    leave_type_id=lt.id,
                    year=year,
                    total_entitled=lt.max_days_per_year,
                ))

        # Sample employee
        if not db.query(User).filter(User.email == "employee@leaveflow.com").first():
            mgr_emp = db.query(Employee).filter(Employee.email == "manager@leaveflow.com").first()
            emp_user = User(
                email="employee@leaveflow.com",
                hashed_password=hash_password("Emp@123456"),
                role="employee",
            )
            db.add(emp_user)
            db.flush()

            emp = Employee(
                employee_id="EMP0003",
                user_id=emp_user.id,
                full_name="John Employee",
                email="employee@leaveflow.com",
                department_id=dept_map["Engineering"].id,
                designation="Software Engineer",
                joining_date=date(2023, 3, 15),
                employment_type="full_time",
                gender="male",
                reporting_manager_id=mgr_emp.id if mgr_emp else None,
            )
            db.add(emp)
            db.flush()

            year = date.today().year
            for lt in db.query(LeaveType).all():
                db.add(LeaveBalance(
                    employee_id=emp.id,
                    leave_type_id=lt.id,
                    year=year,
                    total_entitled=lt.max_days_per_year,
                ))

        # Default holidays for current year
        year = date.today().year
        if not db.query(Holiday).filter(Holiday.year == year).first():
            holidays = [
                {"name": "New Year's Day",       "date": date(year, 1, 1),   "holiday_type": "national"},
                {"name": "Republic Day",         "date": date(year, 1, 26),  "holiday_type": "national"},
                {"name": "Holi",                 "date": date(year, 3, 14),  "holiday_type": "national"},
                {"name": "Good Friday",          "date": date(year, 4, 18),  "holiday_type": "national"},
                {"name": "Independence Day",     "date": date(year, 8, 15),  "holiday_type": "national"},
                {"name": "Gandhi Jayanti",       "date": date(year, 10, 2),  "holiday_type": "national"},
                {"name": "Dussehra",             "date": date(year, 10, 2),  "holiday_type": "national"},
                {"name": "Diwali",               "date": date(year, 10, 20), "holiday_type": "national"},
                {"name": "Christmas Day",        "date": date(year, 12, 25), "holiday_type": "national"},
            ]
            for h_data in holidays:
                db.add(Holiday(**h_data, year=year))

        if db.query(ClientGroup).count() == 0:
            corp = ClientGroup(name="Corporate Services", code="CORP")
            delivery = ClientGroup(name="Delivery Group", code="DLV")
            db.add_all([corp, delivery])
            db.flush()

            corp_fin = FilingDepartment(client_group_id=corp.id, name="Finance", code="FIN")
            corp_hr = FilingDepartment(client_group_id=corp.id, name="Human Resources", code="HR")
            delivery_ops = FilingDepartment(client_group_id=delivery.id, name="Operations", code="OPS")
            db.add_all([corp_fin, corp_hr, delivery_ops])
            db.flush()

            payroll = SubDepartment(
                client_group_id=corp.id,
                department_id=corp_fin.id,
                name="Payroll",
                code="PAY",
            )
            compliance = SubDepartment(
                client_group_id=corp.id,
                department_id=corp_fin.id,
                name="Compliance",
                code="CMP",
            )
            recruiting = SubDepartment(
                client_group_id=corp.id,
                department_id=corp_hr.id,
                name="Talent Acquisition",
                code="TA",
            )
            shared = SubDepartment(
                client_group_id=delivery.id,
                department_id=delivery_ops.id,
                name="Shared Services",
                code="SS",
            )
            db.add_all([payroll, compliance, recruiting, shared])
            db.flush()

            db.add_all([
                Project(sub_client_id=payroll.id, name="Monthly Payroll", code="PAY-01"),
                Project(sub_client_id=compliance.id, name="Statutory Filing", code="CMP-01"),
                Project(sub_client_id=recruiting.id, name="Campus Hiring", code="TA-01"),
                Project(sub_client_id=shared.id, name="Operations Excellence", code="OPS-01"),
            ])

        db.commit()
        print("✓ Database seeded successfully")
    except Exception as e:
        db.rollback()
        print(f"⚠ Seed warning: {e}")
    finally:
        db.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create all tables
    from .models.models import (
        AppActivityLog, AuditLog, ClientGroup, Department, DropboxUploadLog,
        Employee, FileActivityLog, FilingDepartment, Holiday, LeaveApplication,
        LeaveBalance, LeavePolicy, LeaveType, Notification, Project,
        SubDepartment, User
    )
    m.Base.metadata.create_all(bind=engine)
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    os.makedirs(f"{settings.UPLOAD_DIR}/photos", exist_ok=True)
    os.makedirs(f"{settings.UPLOAD_DIR}/documents", exist_ok=True)
    _seed_db()
    yield


app = FastAPI(
    title="LeaveFlow API",
    description="Employee Leave Management System",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static files
if os.path.exists(settings.UPLOAD_DIR):
    app.mount("/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")

# Routers
from .api.routes import auth, employees, departments, leave_types, leave_applications
from .api.routes import holidays, leave_policy, dashboard, reports, notifications
from .api.routes import desktop_agent

app.include_router(auth.router,               prefix="/api")
app.include_router(employees.router,          prefix="/api")
app.include_router(departments.router,        prefix="/api")
app.include_router(leave_types.router,        prefix="/api")
app.include_router(leave_applications.router, prefix="/api")
app.include_router(holidays.router,           prefix="/api")
app.include_router(leave_policy.router,       prefix="/api")
app.include_router(dashboard.router,          prefix="/api")
app.include_router(reports.router,            prefix="/api")
app.include_router(notifications.router,      prefix="/api")
app.include_router(desktop_agent.router,      prefix="/api")


@app.get("/")
def root():
    return {"message": "LeaveFlow API", "version": "1.0.0", "docs": "/docs"}


@app.get("/health")
def health():
    return {"status": "ok"}
