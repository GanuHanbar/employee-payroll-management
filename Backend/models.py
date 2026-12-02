from datetime import datetime, date
from sqlalchemy import Column, Integer, String, Numeric, Date, DateTime, ForeignKey
from sqlalchemy.orm import relationship
import enum
from database import Base

class EmployeeStatus(str, enum.Enum):
    ACTIVE = "ACTIVE"
    ON_LEAVE = "ON_LEAVE"
    TERMINATED = "TERMINATED"

class PayrollStatus(str, enum.Enum):
    DRAFT = "DRAFT"
    PAID = "PAID"

class Employee(Base):
    __tablename__ = "employees"

    id = Column(Integer, primary_key=True, index=True)
    first_name = Column(String(50), nullable=False)
    last_name = Column(String(50), nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    department = Column(String(50), index=True, nullable=False)
    designation = Column(String(50), nullable=False)
    base_salary = Column(Numeric(10, 2), nullable=False)
    status = Column(String(20), default=EmployeeStatus.ACTIVE.value)
    joining_date = Column(Date, default=date.today)

    payrolls = relationship("PayrollRecord", back_populates="employee")

class PayrollRecord(Base):
    __tablename__ = "payroll_records"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id"), nullable=False)
    pay_period = Column(String(7), nullable=False)  # Format: "YYYY-MM"
    
    base_salary = Column(Numeric(10, 2), nullable=False)
    allowances = Column(Numeric(10, 2), default=0.00)
    deductions = Column(Numeric(10, 2), default=0.00)
    tax = Column(Numeric(10, 2), default=0.00)
    net_salary = Column(Numeric(10, 2), nullable=False)
    
    status = Column(String(20), default=PayrollStatus.DRAFT.value)
    processed_at = Column(DateTime, default=datetime.utcnow)

    employee = relationship("Employee", back_populates="payrolls")