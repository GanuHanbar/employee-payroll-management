from fastapi import FastAPI, Depends, status
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date
from typing import Optional, List
import models, schemas, crud
from database import engine, get_db
from typing import List
from database import engine, Base
import models

# This automatically creates the employees and payroll_records tables in PostgreSQL
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Employee & Payroll API",
    version="1.0.0",
    description="Clean API using GET, POST, PUT, and DELETE methods."
)

# --- Employee Endpoints ---

@app.post("/employees/", response_model=schemas.EmployeeResponse, status_code=status.HTTP_201_CREATED, tags=["Employees"])
def register_employee(emp: schemas.EmployeeCreate, db: Session = Depends(get_db)):
    return crud.create_employee(db, emp)

@app.get("/employees/", response_model=List[schemas.EmployeeResponse], tags=["Employees"])
def list_employees(
    department: Optional[str] = None,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    return crud.get_employees(db, skip=skip, limit=limit, department=department)

@app.get(
    "/employees/search/",
    response_model=List[schemas.EmployeeResponse],
    tags=["Employees"]
)
def search_employee_records(
    employee_id: Optional[int] = None,
    joining_date: Optional[date] = None,
    db: Session = Depends(get_db)
):
    return crud.search_employees(db, employee_id=employee_id, joining_date=joining_date)

@app.get("/employees/{employee_id}", response_model=schemas.EmployeeResponse, tags=["Employees"])
def get_employee(employee_id: int, db: Session = Depends(get_db)):
    return crud.get_employee_by_id(db, employee_id)

@app.put("/employees/{employee_id}", response_model=schemas.EmployeeResponse, tags=["Employees"])
def update_employee_details(
    employee_id: int, 
    emp_update: schemas.EmployeeUpdate, 
    db: Session = Depends(get_db)
):
    return crud.update_employee(db, employee_id, emp_update)

@app.delete("/employees/{employee_id}", tags=["Employees"])
def remove_employee(employee_id: int, db: Session = Depends(get_db)):
    return crud.delete_employee(db, employee_id)

# --- Payroll Endpoints ---

@app.post("/employees/{employee_id}/payroll", response_model=schemas.PayrollResponse, status_code=status.HTTP_201_CREATED, tags=["Payroll"])
def generate_payslip(
    employee_id: int,
    payload: schemas.PayrollGenerateRequest,
    db: Session = Depends(get_db)
):
    return crud.process_payroll(db, employee_id, payload)

@app.get(
    "/employees/{employee_id}/payrolls",
    response_model=List[schemas.PayrollResponse],
    tags=["Payrolls"]
)
def get_all_employee_payrolls(
    employee_id: int,
    db: Session = Depends(get_db)
):
    return crud.get_payrolls_for_employee(db, employee_id)

@app.get(
    "/employees/{employee_id}/payrolls/{pay_period}",
    response_model=schemas.PayrollResponse,
    tags=["Payrolls"]
)
def get_single_payroll_period(
    employee_id: int,
    pay_period: str,
    db: Session = Depends(get_db)
):
    return crud.get_payroll_by_period(db, employee_id, pay_period)


@app.delete(
    "/employees/{employee_id}/payrolls/{pay_period}",
    tags=["Payrolls"]
)
def remove_payroll_period(
    employee_id: int,
    pay_period: str,
    db: Session = Depends(get_db)
):
    return crud.delete_payroll_by_period(db, employee_id, pay_period)

@app.delete(
    "/employees/{employee_id}/payrolls",
    tags=["Payrolls"]
)
def remove_all_payrolls(
    employee_id: int,
    db: Session = Depends(get_db)
):
    return crud.delete_all_payrolls_for_employee(db, employee_id)