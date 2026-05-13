from pydantic import BaseModel
from typing import Optional, List
from datetime import date, datetime


# ── Leave Types ───────────────────────────────────────────────────────────────
class LeaveTypeBase(BaseModel):
    name: str
    code: str
    description: Optional[str] = None
    is_paid: bool = True
    max_days_per_year: float = 0
    max_consecutive_days: Optional[float] = None
    carry_forward: bool = False
    max_carry_forward_days: Optional[float] = None
    document_required: bool = False
    document_required_after_days: Optional[int] = None
    auto_approval: bool = False
    applicable_gender: Optional[str] = None
    min_service_months: int = 0
    color: str = "#6366f1"


class LeaveTypeCreate(LeaveTypeBase):
    pass


class LeaveTypeUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    is_paid: Optional[bool] = None
    max_days_per_year: Optional[float] = None
    max_consecutive_days: Optional[float] = None
    carry_forward: Optional[bool] = None
    max_carry_forward_days: Optional[float] = None
    document_required: Optional[bool] = None
    document_required_after_days: Optional[int] = None
    auto_approval: Optional[bool] = None
    applicable_gender: Optional[str] = None
    min_service_months: Optional[int] = None
    color: Optional[str] = None
    is_active: Optional[bool] = None


class LeaveTypeOut(LeaveTypeBase):
    id: int
    is_active: bool

    class Config:
        from_attributes = True


# ── Leave Applications ────────────────────────────────────────────────────────
class LeaveApplicationCreate(BaseModel):
    leave_type_id: int
    from_date: date
    to_date: date
    reason: str


class LeaveApprovalRequest(BaseModel):
    action: str  # approve|reject
    comment: Optional[str] = None


class LeaveCancelRequest(BaseModel):
    reason: Optional[str] = None


class LeaveTypeBrief(BaseModel):
    id: int
    name: str
    code: str
    color: str
    is_paid: bool

    class Config:
        from_attributes = True


class EmployeeBrief(BaseModel):
    id: int
    employee_id: str
    full_name: str
    designation: Optional[str] = None

    class Config:
        from_attributes = True


class LeaveApplicationOut(BaseModel):
    id: int
    application_number: str
    employee: EmployeeBrief
    leave_type: LeaveTypeBrief
    from_date: date
    to_date: date
    total_days: float
    reason: str
    status: str
    document_path: Optional[str] = None
    first_approver: Optional[EmployeeBrief] = None
    first_approver_status: Optional[str] = None
    first_approver_comment: Optional[str] = None
    first_approved_at: Optional[datetime] = None
    second_approver: Optional[EmployeeBrief] = None
    second_approver_status: Optional[str] = None
    second_approver_comment: Optional[str] = None
    second_approved_at: Optional[datetime] = None
    cancellation_reason: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


# ── Leave Balances ────────────────────────────────────────────────────────────
class LeaveBalanceOut(BaseModel):
    id: int
    leave_type: LeaveTypeBrief
    year: int
    total_entitled: float
    used: float
    carried_forward: float
    accrued: float
    available: float

    class Config:
        from_attributes = True


# ── Holidays ──────────────────────────────────────────────────────────────────
class HolidayCreate(BaseModel):
    name: str
    date: date
    holiday_type: str = "national"
    description: Optional[str] = None
    is_optional: bool = False
    year: Optional[int] = None


class HolidayUpdate(BaseModel):
    name: Optional[str] = None
    date: Optional[date] = None
    holiday_type: Optional[str] = None
    description: Optional[str] = None
    is_optional: Optional[bool] = None


class HolidayOut(BaseModel):
    id: int
    name: str
    date: date
    holiday_type: str
    description: Optional[str] = None
    is_optional: bool
    year: Optional[int] = None

    class Config:
        from_attributes = True


# ── Leave Policy ──────────────────────────────────────────────────────────────
class LeavePolicyCreate(BaseModel):
    leave_type_id: int
    employment_type: str = "full_time"
    annual_limit: float = 0
    monthly_accrual: Optional[float] = None
    carry_forward_limit: Optional[float] = None
    sandwich_rule: bool = False
    probation_restricted: bool = False
    probation_months: int = 6
    max_consecutive_days: Optional[float] = None
    min_notice_days: int = 0


class LeavePolicyUpdate(BaseModel):
    annual_limit: Optional[float] = None
    monthly_accrual: Optional[float] = None
    carry_forward_limit: Optional[float] = None
    sandwich_rule: Optional[bool] = None
    probation_restricted: Optional[bool] = None
    probation_months: Optional[int] = None
    max_consecutive_days: Optional[float] = None
    min_notice_days: Optional[int] = None
    is_active: Optional[bool] = None


class LeavePolicyOut(BaseModel):
    id: int
    leave_type: LeaveTypeBrief
    employment_type: str
    annual_limit: float
    monthly_accrual: Optional[float] = None
    carry_forward_limit: Optional[float] = None
    sandwich_rule: bool
    probation_restricted: bool
    probation_months: int
    max_consecutive_days: Optional[float] = None
    min_notice_days: int
    is_active: bool

    class Config:
        from_attributes = True
