from sqlalchemy import (
    Column, Integer, String, Text, Boolean, DateTime,
    Date, Float, ForeignKey, JSON, UniqueConstraint
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from ..core.database import Base


# ── Users ─────────────────────────────────────────────────────────────────────
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False, default="employee")  # admin|hr|manager|employee
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    employee = relationship("Employee", back_populates="user", uselist=False)
    notifications = relationship("Notification", back_populates="user", cascade="all, delete-orphan")


# ── Departments ───────────────────────────────────────────────────────────────
class Department(Base):
    __tablename__ = "departments"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, unique=True)
    code = Column(String(20), unique=True)
    description = Column(Text)
    head_id = Column(Integer, ForeignKey("employees.id"), nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    employees = relationship("Employee", back_populates="department", foreign_keys="Employee.department_id")


class ClientGroup(Base):
    __tablename__ = "client_groups"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False, unique=True)
    code = Column(String(30), unique=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class FilingDepartment(Base):
    __tablename__ = "filing_departments"

    id = Column(Integer, primary_key=True, index=True)
    client_group_id = Column(Integer, ForeignKey("client_groups.id"), nullable=False, index=True)
    name = Column(String(150), nullable=False)
    code = Column(String(30))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class SubDepartment(Base):
    __tablename__ = "sub_departments"

    id = Column(Integer, primary_key=True, index=True)
    client_group_id = Column(Integer, ForeignKey("client_groups.id"), nullable=False, index=True)
    department_id = Column(Integer, ForeignKey("filing_departments.id"), nullable=False, index=True)
    name = Column(String(150), nullable=False)
    code = Column(String(30))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    sub_client_id = Column(Integer, ForeignKey("sub_departments.id"), nullable=False, index=True)
    name = Column(String(200), nullable=False)
    code = Column(String(40))
    description = Column(Text)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


# ── Employees ─────────────────────────────────────────────────────────────────
class Employee(Base):
    __tablename__ = "employees"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(String(20), unique=True, nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=True)
    full_name = Column(String(200), nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)
    phone = Column(String(20))
    department_id = Column(Integer, ForeignKey("departments.id"), nullable=True)
    designation = Column(String(100))
    reporting_manager_id = Column(Integer, ForeignKey("employees.id"), nullable=True)
    joining_date = Column(Date)
    employment_type = Column(String(30), default="full_time")  # full_time|part_time|contract|intern
    is_active = Column(Boolean, default=True)
    profile_picture = Column(String(500))
    gender = Column(String(10))  # male|female|other
    date_of_birth = Column(Date)
    address = Column(Text)
    emergency_contact = Column(String(100))
    emergency_phone = Column(String(20))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    user = relationship("User", back_populates="employee")
    department = relationship("Department", back_populates="employees", foreign_keys=[department_id])
    reporting_manager = relationship(
        "Employee", remote_side=[id], foreign_keys=[reporting_manager_id], back_populates="direct_reports"
    )
    direct_reports = relationship("Employee", foreign_keys=[reporting_manager_id], back_populates="reporting_manager")
    leave_applications = relationship(
        "LeaveApplication", foreign_keys="LeaveApplication.employee_id", back_populates="employee"
    )
    leave_balances = relationship("LeaveBalance", back_populates="employee", cascade="all, delete-orphan")


# ── Leave Types ───────────────────────────────────────────────────────────────
class LeaveType(Base):
    __tablename__ = "leave_types"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, unique=True)
    code = Column(String(20), unique=True, nullable=False)
    description = Column(Text)
    is_paid = Column(Boolean, default=True)
    max_days_per_year = Column(Float, default=0)
    max_consecutive_days = Column(Float, nullable=True)
    carry_forward = Column(Boolean, default=False)
    max_carry_forward_days = Column(Float, nullable=True)
    document_required = Column(Boolean, default=False)
    document_required_after_days = Column(Integer, nullable=True)
    auto_approval = Column(Boolean, default=False)
    applicable_gender = Column(String(10), nullable=True)  # male|female|null=all
    min_service_months = Column(Integer, default=0)
    color = Column(String(20), default="#6366f1")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    leave_applications = relationship("LeaveApplication", back_populates="leave_type")
    leave_balances = relationship("LeaveBalance", back_populates="leave_type")


# ── Leave Applications ────────────────────────────────────────────────────────
class LeaveApplication(Base):
    __tablename__ = "leave_applications"

    id = Column(Integer, primary_key=True, index=True)
    application_number = Column(String(20), unique=True, index=True, nullable=False)
    employee_id = Column(Integer, ForeignKey("employees.id"), nullable=False)
    leave_type_id = Column(Integer, ForeignKey("leave_types.id"), nullable=False)
    from_date = Column(Date, nullable=False)
    to_date = Column(Date, nullable=False)
    total_days = Column(Float, nullable=False)
    reason = Column(Text, nullable=False)
    status = Column(String(20), default="pending")  # pending|approved|rejected|cancelled|withdrawn
    document_path = Column(String(500))

    # First-level approval (manager)
    first_approver_id = Column(Integer, ForeignKey("employees.id"), nullable=True)
    first_approver_status = Column(String(20), nullable=True)
    first_approver_comment = Column(Text)
    first_approved_at = Column(DateTime(timezone=True))

    # Second-level approval (HR)
    second_approver_id = Column(Integer, ForeignKey("employees.id"), nullable=True)
    second_approver_status = Column(String(20), nullable=True)
    second_approver_comment = Column(Text)
    second_approved_at = Column(DateTime(timezone=True))

    cancelled_at = Column(DateTime(timezone=True))
    cancellation_reason = Column(Text)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    employee = relationship("Employee", foreign_keys=[employee_id], back_populates="leave_applications")
    leave_type = relationship("LeaveType", back_populates="leave_applications")
    first_approver = relationship("Employee", foreign_keys=[first_approver_id])
    second_approver = relationship("Employee", foreign_keys=[second_approver_id])


# ── Leave Balances ────────────────────────────────────────────────────────────
class LeaveBalance(Base):
    __tablename__ = "leave_balances"
    __table_args__ = (UniqueConstraint("employee_id", "leave_type_id", "year"),)

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id"), nullable=False)
    leave_type_id = Column(Integer, ForeignKey("leave_types.id"), nullable=False)
    year = Column(Integer, nullable=False)
    total_entitled = Column(Float, default=0)
    used = Column(Float, default=0)
    carried_forward = Column(Float, default=0)
    accrued = Column(Float, default=0)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    employee = relationship("Employee", back_populates="leave_balances")
    leave_type = relationship("LeaveType", back_populates="leave_balances")

    @property
    def available(self):
        return max(0, self.total_entitled + self.carried_forward + self.accrued - self.used)


# ── Holidays ──────────────────────────────────────────────────────────────────
class Holiday(Base):
    __tablename__ = "holidays"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    date = Column(Date, nullable=False)
    holiday_type = Column(String(20), default="national")  # national|state|company|optional
    description = Column(Text)
    is_optional = Column(Boolean, default=False)
    year = Column(Integer)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


# ── Leave Policies ────────────────────────────────────────────────────────────
class LeavePolicy(Base):
    __tablename__ = "leave_policies"

    id = Column(Integer, primary_key=True, index=True)
    leave_type_id = Column(Integer, ForeignKey("leave_types.id"), nullable=False)
    employment_type = Column(String(30), default="full_time")
    annual_limit = Column(Float, default=0)
    monthly_accrual = Column(Float, nullable=True)
    carry_forward_limit = Column(Float, nullable=True)
    sandwich_rule = Column(Boolean, default=False)
    probation_restricted = Column(Boolean, default=False)
    probation_months = Column(Integer, default=6)
    max_consecutive_days = Column(Float, nullable=True)
    min_notice_days = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    leave_type = relationship("LeaveType")


# ── Notifications ─────────────────────────────────────────────────────────────
class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String(200), nullable=False)
    message = Column(Text, nullable=False)
    type = Column(String(20), default="info")  # info|success|warning|error
    is_read = Column(Boolean, default=False)
    related_type = Column(String(50))
    related_id = Column(Integer)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="notifications")


# ── Audit Logs ────────────────────────────────────────────────────────────────
class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    action = Column(String(100), nullable=False)
    entity_type = Column(String(50))
    entity_id = Column(Integer)
    old_values = Column(JSON)
    new_values = Column(JSON)
    ip_address = Column(String(45))
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class AppActivityLog(Base):
    __tablename__ = "app_activity_logs"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id"), nullable=False, index=True)
    app_name = Column(String(150), nullable=False)
    window_title = Column(String(500))
    start_time = Column(DateTime(timezone=True), nullable=False)
    end_time = Column(DateTime(timezone=True), nullable=False)
    duration_seconds = Column(Integer, nullable=False, default=0)
    is_productive = Column(Boolean, default=True)
    category = Column(String(50), default="other")
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class FileActivityLog(Base):
    __tablename__ = "file_activity_logs"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id"), nullable=False, index=True)
    filename = Column(String(255), nullable=False)
    original_path = Column(String(1000))
    file_ext = Column(String(20))
    client_group_id = Column(Integer, ForeignKey("client_groups.id"), index=True)
    department_id = Column(Integer, ForeignKey("filing_departments.id"), index=True)
    sub_client_id = Column(Integer, ForeignKey("sub_departments.id"), index=True)
    project_id = Column(Integer, ForeignKey("projects.id"), index=True)
    opened_at = Column(DateTime(timezone=True), nullable=False)
    closed_at = Column(DateTime(timezone=True))
    duration_seconds = Column(Integer)
    dropbox_path = Column(String(1000))
    status = Column(String(50), nullable=False, default="opened")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class DropboxUploadLog(Base):
    __tablename__ = "dropbox_upload_logs"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id"), nullable=False, index=True)
    upload_id = Column(Integer, ForeignKey("file_activity_logs.id"), nullable=True, index=True)
    filename = Column(String(255), nullable=False)
    dropbox_path = Column(String(1000), nullable=False)
    status = Column(String(50), nullable=False, default="queued")
    retry_count = Column(Integer, nullable=False, default=0)
    error_message = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
