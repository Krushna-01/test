from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import date


class DepartmentBase(BaseModel):
    name: str
    code: Optional[str] = None
    description: Optional[str] = None


class DepartmentCreate(DepartmentBase):
    pass


class DepartmentUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None


class DepartmentOut(DepartmentBase):
    id: int
    is_active: bool

    class Config:
        from_attributes = True


class EmployeeBase(BaseModel):
    full_name: str
    email: EmailStr
    phone: Optional[str] = None
    department_id: Optional[int] = None
    designation: Optional[str] = None
    reporting_manager_id: Optional[int] = None
    joining_date: Optional[date] = None
    employment_type: str = "full_time"
    gender: Optional[str] = None
    date_of_birth: Optional[date] = None
    address: Optional[str] = None
    emergency_contact: Optional[str] = None
    emergency_phone: Optional[str] = None


class EmployeeCreate(EmployeeBase):
    password: str
    role: str = "employee"


class EmployeeUpdate(BaseModel):
    full_name: Optional[str] = None
    phone: Optional[str] = None
    department_id: Optional[int] = None
    designation: Optional[str] = None
    reporting_manager_id: Optional[int] = None
    joining_date: Optional[date] = None
    employment_type: Optional[str] = None
    is_active: Optional[bool] = None
    gender: Optional[str] = None
    date_of_birth: Optional[date] = None
    address: Optional[str] = None
    emergency_contact: Optional[str] = None
    emergency_phone: Optional[str] = None
    role: Optional[str] = None


class ManagerBrief(BaseModel):
    id: int
    full_name: str
    employee_id: str

    class Config:
        from_attributes = True


class EmployeeOut(EmployeeBase):
    id: int
    employee_id: str
    is_active: bool
    department: Optional[DepartmentOut] = None
    reporting_manager: Optional[ManagerBrief] = None
    role: Optional[str] = None

    class Config:
        from_attributes = True


class EmployeeListItem(BaseModel):
    id: int
    employee_id: str
    full_name: str
    email: str
    phone: Optional[str] = None
    designation: Optional[str] = None
    employment_type: str
    is_active: bool
    department: Optional[DepartmentOut] = None
    reporting_manager: Optional[ManagerBrief] = None
    joining_date: Optional[date] = None
    role: Optional[str] = None

    class Config:
        from_attributes = True
