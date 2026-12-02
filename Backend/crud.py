from decimal import Decimal
from sqlalchemy.orm import Session
from fastapi import HTTPException
import models, schemas
from datetime import date
from typing import Optional

# --- Employee CRUD Operations ---

def create_employee(db: Session, emp: schemas.EmployeeCreate):
    existing = db.query(models.Employee).filter(models.Employee.email == emp.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Employee email already registered")
    
    db_emp = models.Employee(**emp.model_dump())
    db.add(db_emp)
    db.commit()
    db.refresh(db_emp)
    return db_emp

def get_employees(db: Session, skip: int = 0, limit: int = 50, department: str = None):
    query = db.query(models.Employee)

    # 1. Department existence check
    if department:
        exists = query.filter(models.Employee.department == department).first()
        if not exists:
            raise HTTPException(
                status_code=404, 
                detail=f"Department '{department}' not found or has no employees"
            )
        query = query.filter(models.Employee.department == department)

    # 2. Check total matching records
    total_count = query.count()

    if total_count == 0:
        raise HTTPException(
            status_code=404, 
            detail="No employees found"
        )

    # 3. Check if skip exceeds total available records
    if skip >= total_count:
        raise HTTPException(
            status_code=404, 
            detail=f"Page not found. 'skip' ({skip}) exceeds total records ({total_count})"
        )

    return query.offset(skip).limit(limit).all()
def get_employee_by_id(db: Session, employee_id: int):
    emp = db.query(models.Employee).filter(models.Employee.id == employee_id).first()
    if not emp:
        raise HTTPException(status_code=404, detail="Employee not found")
    return emp

def update_employee(db: Session, employee_id: int, emp_update: schemas.EmployeeUpdate):
    db_emp = get_employee_by_id(db, employee_id)

    # 1. Extract ONLY the fields that were provided in the request
    update_data = emp_update.model_dump(exclude_unset=True)

    # If the user sent an empty body {}
    if not update_data:
        raise HTTPException(status_code=400, detail="No fields provided to update")

    # 2. Check email conflict ONLY IF email is being updated
    if "email" in update_data:
        email_conflict = db.query(models.Employee).filter(
            models.Employee.email == update_data["email"],
            models.Employee.id != employee_id
        ).first()
        if email_conflict:
            raise HTTPException(status_code=400, detail="Email is already used by another employee")

    # 3. Update ONLY the provided fields, keeping the rest as they were
    for key, value in update_data.items():
        setattr(db_emp, key, value)

    db.commit()
    db.refresh(db_emp)
    return db_emp


def search_employees(db: Session, employee_id: Optional[int] = None, joining_date: Optional[date] = None):
    # Validation logic inside crud
    if employee_id is None and joining_date is None:
        raise HTTPException(
            status_code=400,
            detail="Provide at least an Employee ID or Joining Date."
        )

    query = db.query(models.Employee)

    if employee_id is not None:
        query = query.filter(models.Employee.id == employee_id)

    if joining_date is not None:
        query = query.filter(models.Employee.joining_date == joining_date)

    results = query.all()

    if not results:
        raise HTTPException(
            status_code=404,
            detail="No employee matching the specified criteria found."
        )

    return results

def delete_employee(db: Session, employee_id: int):
    db_emp = get_employee_by_id(db, employee_id)
    db.delete(db_emp)
    db.commit()
    return {"message": "Employee deleted successfully"}

# --- Payroll CRUD Operations ---

def process_payroll(db: Session, employee_id: int, pay_data: schemas.PayrollGenerateRequest):
    emp = get_employee_by_id(db, employee_id)
    
    if emp.status != models.EmployeeStatus.ACTIVE.value:
        raise HTTPException(status_code=400, detail="Cannot process payroll for inactive employee")

    # Prevent duplicate payroll for the same month
    exists = db.query(models.PayrollRecord).filter(
        models.PayrollRecord.employee_id == employee_id,
        models.PayrollRecord.pay_period == pay_data.pay_period
    ).first()
    if exists:
        raise HTTPException(
            status_code=400,
            detail=f"Payroll for period {pay_data.pay_period} already exists for this employee"
        )

    base = Decimal(str(emp.base_salary))
    gross_earnings = base + pay_data.allowances
    taxable_amount = max(Decimal("0.00"), gross_earnings - pay_data.deductions)
    tax_amount = (taxable_amount * (pay_data.tax_rate_percent / Decimal("100"))).quantize(Decimal("0.01"))
    net = (gross_earnings - pay_data.deductions - tax_amount).quantize(Decimal("0.01"))

    record = models.PayrollRecord(
        employee_id=emp.id,
        pay_period=pay_data.pay_period,
        base_salary=base,
        allowances=pay_data.allowances,
        deductions=pay_data.deductions,
        tax=tax_amount,
        net_salary=net,
        status=models.PayrollStatus.PAID.value
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record

def get_payrolls_for_employee(db: Session, employee_id: int):
    # Ensure the employee exists
    get_employee_by_id(db, employee_id)
    
    return db.query(models.PayrollRecord).filter(
        models.PayrollRecord.employee_id == employee_id
    ).all()


def get_payroll_by_period(db: Session, employee_id: int, pay_period: str):
    # Verify the employee exists first
    get_employee_by_id(db, employee_id)
    
    record = db.query(models.PayrollRecord).filter(
        models.PayrollRecord.employee_id == employee_id,
        models.PayrollRecord.pay_period == pay_period
    ).first()
    
    if not record:
        raise HTTPException(
            status_code=404,
            detail=f"Payroll record for employee {employee_id} during period '{pay_period}' not found"
        )
    return record


def delete_payroll_by_period(db: Session, employee_id: int, pay_period: str):
    record = get_payroll_by_period(db, employee_id, pay_period)
    
    db.delete(record)
    db.commit()
    return {"message": f"Payroll record for employee {employee_id} and period '{pay_period}' deleted successfully"}

def delete_all_payrolls_for_employee(db: Session, employee_id: int):
    # Ensure the employee exists
    get_employee_by_id(db, employee_id)
    
    deleted_count = db.query(models.PayrollRecord).filter(
        models.PayrollRecord.employee_id == employee_id
    ).delete()
    
    db.commit()
    return {"message": f"All {deleted_count} payroll record(s) for employee {employee_id} deleted successfully"}

