from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Optional

from .database_setup import engine, get_db, Base
from .models import Employee
from .schemas import EmployeeCreate, EmployeeUpdate, EmployeeResponse
from employee_management_system.backend import crud

# Create database tables
Base.metadata.create_all(bind=engine)

# Initialize FastAPI app
app = FastAPI(
    title="Employee Management API",
    description="API for JALA Academy Employee Management System",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Root endpoint
@app.get("/")
def root():
    return {
        "message": "Employee Management API",
        "docs": "/docs",
        "status": "running"
    }

# CREATE - Add new employee
@app.post("/employees/", response_model=EmployeeResponse, status_code=status.HTTP_201_CREATED)
def create_employee(employee: EmployeeCreate, db: Session = Depends(get_db)):
    db_employee = crud.get_employee_by_email(db, email=employee.email)
    if db_employee:
        raise HTTPException(status_code=400, detail="Email already registered")
    return crud.create_employee(db=db, employee=employee)

# READ - Get all employees
@app.get("/employees/", response_model=List[EmployeeResponse])
def get_employees(
    skip: int = 0,
    limit: int = 100,
    search: Optional[str] = None,
    department: Optional[str] = None,
    db: Session = Depends(get_db)
):
    employees = crud.get_employees(db, skip=skip, limit=limit, search=search, department=department)
    return employees

# READ - Get single employee
@app.get("/employees/{employee_id}", response_model=EmployeeResponse)
def get_employee(employee_id: int, db: Session = Depends(get_db)):
    db_employee = crud.get_employee(db, employee_id=employee_id)
    if db_employee is None:
        raise HTTPException(status_code=404, detail="Employee not found")
    return db_employee

# UPDATE - Update employee
@app.put("/employees/{employee_id}", response_model=EmployeeResponse)
def update_employee(employee_id: int, employee: EmployeeUpdate, db: Session = Depends(get_db)):
    db_employee = crud.update_employee(db, employee_id=employee_id, employee=employee)
    if db_employee is None:
        raise HTTPException(status_code=404, detail="Employee not found")
    return db_employee

# DELETE - Delete employee
@app.delete("/employees/{employee_id}")
def delete_employee(employee_id: int, db: Session = Depends(get_db)):
    success = crud.delete_employee(db, employee_id=employee_id)
    if not success:
        raise HTTPException(status_code=404, detail="Employee not found")
    return {"message": "Employee deleted successfully"}

# BULK DELETE
@app.post("/employees/bulk-delete/")
def bulk_delete_employees(employee_ids: List[int], db: Session = Depends(get_db)):
    deleted_count = crud.bulk_delete_employees(db, employee_ids=employee_ids)
    return {
        "message": f"{deleted_count} employees deleted successfully",
        "deleted_count": deleted_count
    }

# Get statistics
@app.get("/employees/stats/count")
def get_employee_count(db: Session = Depends(get_db)):
    count = crud.get_employee_count(db)
    return {"total_employees": count}

# Get all departments
@app.get("/departments/")
def get_departments(db: Session = Depends(get_db)):
    departments = crud.get_all_departments(db)
    return {"departments": departments}