from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from decimal import Decimal
from datetime import date, datetime
from models import EmployeeStatus, PayrollStatus

# --- Employee Schemas ---
class EmployeeBase(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr
    department: str
    designation: str
    base_salary: Decimal = Field(..., gt=0, decimal_places=2)

class EmployeeCreate(EmployeeBase):
    joining_date: Optional[date] = None

class EmployeeUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[EmailStr] = None
    department: Optional[str] = None
    designation: Optional[str] = None
    base_salary: Optional[Decimal] = Field(None, gt=0, lt=100000,decimal_places=2)
    status: Optional[EmployeeStatus] = None

class EmployeeResponse(EmployeeBase):
    id: int
    status: EmployeeStatus
    joining_date: date

    class Config:
        from_attributes = True

# --- Payroll Schemas ---
class PayrollGenerateRequest(BaseModel):
    pay_period: str = Field(..., pattern=r"^\d{4}-(0[1-9]|1[0-2])$")
    allowances: Decimal = Field(Decimal("0.00"), ge=0, decimal_places=2)
    deductions: Decimal = Field(Decimal("0.00"), ge=0, decimal_places=2)
    tax_rate_percent: Decimal = Field(Decimal("10.00"), ge=0, le=100)

class PayrollResponse(BaseModel):
    id: int
    employee_id: int
    pay_period: str
    base_salary: Decimal
    allowances: Decimal
    deductions: Decimal
    tax: Decimal
    net_salary: Decimal
    status: PayrollStatus
    processed_at: datetime

    class Config:
        from_attributes = True